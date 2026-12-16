#requires -Version 5.1
<#
  verify.ps1 - acceptance and edge-case verification for ECKernel.lean.

  Runs the acceptance commands (with the project directory `kernel/` as cwd, matching
  `lean --run kernel/ECKernel.lean ...` executed from `DO Kernel/`) and asserts the
  documented JSON contract, including every sample in samples/ and the edge cases in
  tests/.

  Usage (from anywhere):
      powershell -NoProfile -File "DO Kernel\kernel\tests\verify.ps1"

  Exit code 0 iff every check passes; 1 if any check fails.  `lean --run` re-elaborates
  ECKernel.lean for each invocation, so a full run takes about a minute.
#>

$ErrorActionPreference = 'Stop'

$kernelDir = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
if (-not $env:ELAN_HOME) { $env:ELAN_HOME = 'D:\2027Vault\.lean\elan' }
$env:Path = (Join-Path $env:ELAN_HOME 'bin') + ';' + $env:Path
$leanCmd = Get-Command lean -ErrorAction SilentlyContinue
if (-not $leanCmd) {
    Write-Host '[FATAL] lean not found. Set ELAN_HOME (default D:\2027Vault\.lean\elan) and retry.'
    exit 2
}
$leanExe = $leanCmd.Source

$script:checks = 0
$script:failures = @()

function Check {
    param([string]$Name, [bool]$Condition, [string]$Detail = '')
    $script:checks++
    if ($Condition) {
        Write-Host ('[PASS] ' + $Name)
    } else {
        $msg = '[FAIL] ' + $Name
        if ($Detail) { $msg += ' -- ' + $Detail }
        Write-Host $msg
        $script:failures += $Name
    }
}

function Invoke-Lean {
    param([string[]]$LeanArgs)
    $outFile = [System.IO.Path]::GetTempFileName()
    $errFile = [System.IO.Path]::GetTempFileName()
    try {
        $argLine = ($LeanArgs | ForEach-Object {
            if ($_ -match '\s') { '"' + $_ + '"' } else { $_ }
        }) -join ' '
        $p = Start-Process -FilePath $leanExe -ArgumentList $argLine -WorkingDirectory $kernelDir `
            -NoNewWindow -Wait -PassThru -RedirectStandardOutput $outFile -RedirectStandardError $errFile
        return New-Object psobject -Property @{
            ExitCode = $p.ExitCode
            StdOut   = [System.IO.File]::ReadAllText($outFile)
            StdErr   = [System.IO.File]::ReadAllText($errFile)
        }
    } finally {
        Remove-Item -LiteralPath $outFile -Force -ErrorAction SilentlyContinue
        Remove-Item -LiteralPath $errFile -Force -ErrorAction SilentlyContinue
    }
}

function Convert-JsonText {
    param([string]$Text)
    try { return ($Text | ConvertFrom-Json) } catch { return $null }
}

function Get-KindCounts {
    param($Violations)
    $counts = @{}
    foreach ($v in @($Violations | Where-Object { $null -ne $_ })) {
        $k = [string]$v.kind
        if ($counts.ContainsKey($k)) { $counts[$k] = [int]$counts[$k] + 1 } else { $counts[$k] = 1 }
    }
    return $counts
}

function Get-ShapeError {
    param($Violations, [hashtable]$Expected)
    $i = 0
    foreach ($v in @($Violations | Where-Object { $null -ne $_ })) {
        $k = [string]$v.kind
        if (-not $Expected.ContainsKey($k)) { return ('violation ' + $i + ': unknown kind ' + $k) }
        $actual = (@($v.PSObject.Properties.Name) | Sort-Object) -join ','
        if ($actual -ne $Expected[$k]) {
            return ('violation ' + $i + ' (' + $k + '): fields [' + $actual + '], expected [' + $Expected[$k] + ']')
        }
        $i++
    }
    return $null
}

function Get-JsonArray {
    param($Result)
    $parsed = Convert-JsonText $Result.StdOut
    # Unary comma keeps a one-element result an array across the function boundary.
    if ($null -eq $parsed) { return ,@() }
    return ,@($parsed)
}

function Get-Kinds {
    param($Violations)
    return (@($Violations | Where-Object { $null -ne $_ } | ForEach-Object { [string]$_.kind }) -join ',')
}

function Get-Reasons {
    param($Violation)
    return (@($Violation.reasons | Where-Object { $null -ne $_ } | ForEach-Object { [string]$_ }) -join '+')
}

$reportFields = (@('topic', 'routedMode', 'violations', 'validClaims', 'totalClaims',
    'unfundedCount', 'boxShiftCount', 'strippedCount', 'lawInflatedCount',
    'brokenReferenceCount', 'riskScore') | Sort-Object) -join ','

$violationFields = @{
    StrippedUnits     = ((@('kind', 'claimId', 'actor', 'reason', 'detail') | Sort-Object) -join ',')
    LawInflatedAs1P   = ((@('kind', 'claimId', 'actor', 'confidence') | Sort-Object) -join ',')
    UnmarkedBoxShift  = ((@('kind', 'stepIndex', 'premiseId', 'conclusionId', 'fromBox', 'toBox', 'fromLabel', 'toLabel', 'connective') | Sort-Object) -join ',')
    UnfundedLiability = ((@('kind', 'positionName', 'upsideCapturer', 'lossAbsorber', 'hasFundedUnderwriter', 'reasons') | Sort-Object) -join ',')
    BrokenReference   = ((@('kind', 'stepIndex', 'field', 'missingId', 'premiseId', 'conclusionId') | Sort-Object) -join ',')
}

Write-Host ('ECKernel verification (project: ' + $kernelDir + ')')

# --- 0. Compile -----------------------------------------------------------------
$r = Invoke-Lean -LeanArgs @('ECKernel.lean')
Check 'compile: lean ECKernel.lean exits 0 with no messages' ($r.ExitCode -eq 0 -and $r.StdErr.Trim() -eq '' -and $r.StdOut.Trim() -eq '') ('exit=' + $r.ExitCode + ' stderr=[' + $r.StdErr.Trim() + ']')

# --- 1. samples/violating.json --------------------------------------------------
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'samples/violating.json')
Check 'violating: exit 0, stderr empty' ($r.ExitCode -eq 0 -and $r.StdErr.Trim() -eq '') ('exit=' + $r.ExitCode + ' stderr=[' + $r.StdErr.Trim() + ']')
$j = Get-JsonArray $r
Check 'violating: stdout is a JSON array with one report' ($r.StdOut.TrimStart().StartsWith('[') -and $j.Count -eq 1 -and $null -ne $j[0])
$rep = $j[0]
$viols = @($rep.violations | Where-Object { $null -ne $_ })
Check 'violating: routedMode f6_Now' ($rep.routedMode -eq 'f6_Now')
Check 'violating: 13 violations' ($viols.Count -eq 13) ('got ' + $viols.Count)
Check 'violating: report fields exactly match the contract' (((@($rep.PSObject.Properties.Name) | Sort-Object) -join ',') -eq $reportFields)
Check 'violating: every violation has kind + documented fields' ($null -eq (Get-ShapeError -Violations $viols -Expected $violationFields)) ([string](Get-ShapeError -Violations $viols -Expected $violationFields))
$kc = Get-KindCounts $viols
Check 'violating: kind counts stripped=2 lawInflated=1 boxShift=2 brokenRef=4 unfunded=4' ($kc['StrippedUnits'] -eq 2 -and $kc['LawInflatedAs1P'] -eq 1 -and $kc['UnmarkedBoxShift'] -eq 2 -and $kc['BrokenReference'] -eq 4 -and $kc['UnfundedLiability'] -eq 4)
Check 'violating: counters stripped=2, lawInflated=1, boxShift=2, brokenRef=4, unfunded=4' ($rep.strippedCount -eq 2 -and $rep.lawInflatedCount -eq 1 -and $rep.boxShiftCount -eq 2 -and $rep.brokenReferenceCount -eq 4 -and $rep.unfundedCount -eq 4)
Check 'violating: validClaims=3, totalClaims=6' ($rep.validClaims -eq 3 -and $rep.totalClaims -eq 6)
Check 'violating: riskScore=23 and equals weighted counters' ($rep.riskScore -eq 23 -and (($rep.unfundedCount * 3) + ($rep.boxShiftCount * 2) + $rep.strippedCount + $rep.lawInflatedCount + $rep.brokenReferenceCount) -eq $rep.riskScore)
Check 'violating: violation order is claims then steps then positions' ((Get-Kinds $viols) -eq 'StrippedUnits,LawInflatedAs1P,StrippedUnits,UnmarkedBoxShift,UnmarkedBoxShift,BrokenReference,BrokenReference,BrokenReference,BrokenReference,UnfundedLiability,UnfundedLiability,UnfundedLiability,UnfundedLiability')
$s3 = @($viols | Where-Object { $_.kind -eq 'StrippedUnits' -and $_.claimId -eq 'C3' })
$s5 = @($viols | Where-Object { $_.kind -eq 'StrippedUnits' -and $_.claimId -eq 'C5' })
Check 'violating: C3 StrippedUnits reason=noUnits' ($s3.Count -eq 1 -and $s3[0].reason -eq 'noUnits' -and $s3[0].detail -eq 'claim declares no units')
Check 'violating: C5 StrippedUnits reason=blankUnit at index 1' ($s5.Count -eq 1 -and $s5[0].reason -eq 'blankUnit' -and $s5[0].detail -eq 'unit at index 1 is blank')
$l4 = @($viols | Where-Object { $_.kind -eq 'LawInflatedAs1P' -and $_.claimId -eq 'C4' })
Check 'violating: C4 LawInflatedAs1P confidence=100' ($l4.Count -eq 1 -and $l4[0].confidence -eq 100)
$sh = @($viols | Where-Object { $_.kind -eq 'UnmarkedBoxShift' })
Check 'violating: shifts are step 0 (C1 2L->C2 1P) and step 1 (C5 2P->C4 1P)' (
    $sh.Count -eq 2 -and
    $sh[0].stepIndex -eq 0 -and $sh[0].premiseId -eq 'C1' -and $sh[0].conclusionId -eq 'C2' -and $sh[0].fromBox -eq '2L' -and $sh[0].toBox -eq '1P' -and $sh[0].fromLabel -eq '2L (Transcendent Ground)' -and $sh[0].toLabel -eq '1P (Survival Pattern)' -and $sh[0].connective -eq 'therefore' -and
    $sh[1].stepIndex -eq 1 -and $sh[1].premiseId -eq 'C5' -and $sh[1].conclusionId -eq 'C4' -and $sh[1].fromBox -eq '2P' -and $sh[1].toBox -eq '1P' -and $sh[1].connective -eq 'means')
$br = @($viols | Where-Object { $_.kind -eq 'BrokenReference' })
$brSig = (@($br | ForEach-Object { [string]$_.stepIndex + ':' + [string]$_.field + ':' + [string]$_.missingId + ':' + [string]$_.premiseId + ':' + [string]$_.conclusionId }) -join ',')
Check 'violating: broken references (step:field:missingId:premiseId:conclusionId)' ($brSig -eq '3:conclusionId:C99:C2:C99,4:premiseId:C98:C98:C2,6:premiseId:C97:C97:C96,6:conclusionId:C96:C97:C96') ('got ' + $brSig)
$uf = @($viols | Where-Object { $_.kind -eq 'UnfundedLiability' })
$ufSig = (@($uf | ForEach-Object { [string]$_.positionName + '=' + (Get-Reasons $_) }) -join ';')
Check 'violating: unfunded positions and reasons' ($ufSig -eq 'US Household Utility Ratepayer=unfundedUnderwriter+capturerNotAbsorber;Independent Startup Builder=capturerNotAbsorber;Grid Operator=emptyUpsideCapturer+capturerNotAbsorber;Silent Principal=unfundedUnderwriter') ('got ' + $ufSig)
Check 'violating: clean funded position is not flagged' (@($viols | Where-Object { $_.positionName -eq 'Data Center Operator (escrow bond)' }).Count -eq 0)

# --- 2. samples/clean.json ------------------------------------------------------
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'samples/clean.json')
Check 'clean: exit 0, stderr empty' ($r.ExitCode -eq 0 -and $r.StdErr.Trim() -eq '')
$j = Get-JsonArray $r
Check 'clean: stdout is a JSON array with one report' ($r.StdOut.TrimStart().StartsWith('[') -and $j.Count -eq 1 -and $null -ne $j[0])
$rep = $j[0]
Check 'clean: routedMode f4_Then, zero violations' ($rep.routedMode -eq 'f4_Then' -and @($rep.violations | Where-Object { $null -ne $_ }).Count -eq 0)
Check 'clean: all counters zero and riskScore 0' ($rep.strippedCount -eq 0 -and $rep.lawInflatedCount -eq 0 -and $rep.boxShiftCount -eq 0 -and $rep.brokenReferenceCount -eq 0 -and $rep.unfundedCount -eq 0 -and $rep.riskScore -eq 0)
Check 'clean: validClaims=4, totalClaims=4' ($rep.validClaims -eq 4 -and $rep.totalClaims -eq 4)
Check 'clean: report fields exactly match the contract' (((@($rep.PSObject.Properties.Name) | Sort-Object) -join ',') -eq $reportFields)

# --- 3. multi-file audit and legacy single-path modes ---------------------------
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'samples/clean.json', 'samples/violating.json')
$j = Get-JsonArray $r
Check 'audit multi: JSON array of two reports in argument order' ($r.ExitCode -eq 0 -and $r.StdOut.TrimStart().StartsWith('[') -and $j.Count -eq 2 -and $j[0].routedMode -eq 'f4_Then' -and $j[0].riskScore -eq 0 -and $j[1].routedMode -eq 'f6_Now' -and $j[1].riskScore -eq 23)
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'samples/clean.json')
$j = Get-JsonArray $r
Check 'legacy single path: one report object (not an array)' ($r.ExitCode -eq 0 -and $r.StdOut.TrimStart().StartsWith('{') -and $j.Count -eq 1 -and $j[0].routedMode -eq 'f4_Then' -and $j[0].riskScore -eq 0)
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'samples/clean.json')
Check 'audit with one path: still wrapped in a JSON array' ($r.ExitCode -eq 0 -and $r.StdOut.TrimStart().StartsWith('['))

# --- 4. contract mode -----------------------------------------------------------
$contractFields = ((@('title', 'valid', 'rejections') | Sort-Object) -join ',')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'contract', 'samples/contract_valid.json')
$j = Get-JsonArray $r
$c = $j[0]
Check 'contract valid: exit 0, valid=true, zero rejections, title preserved' ($r.ExitCode -eq 0 -and $c.valid -eq $true -and @($c.rejections | Where-Object { $null -ne $_ }).Count -eq 0 -and $c.title -eq 'PJM Data-Center Load Allocation Rule (24-Month 1P Pilot, 2027-2029)')
Check 'contract valid: fields exactly title/valid/rejections' (((@($c.PSObject.Properties.Name) | Sort-Object) -join ',') -eq $contractFields)
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'contract', 'samples/contract_partial.json')
$c = (Get-JsonArray $r)[0]
$rej = (@($c.rejections | Where-Object { $null -ne $_ } | ForEach-Object { [string]$_ }) -join ',')
Check 'contract partial: valid=false, rejections UnboundedUnits,UnfundedTailRisk' ($r.ExitCode -eq 0 -and $c.valid -eq $false -and $rej -eq 'UnboundedUnits,UnfundedTailRisk') ('got ' + $rej)
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'contract', 'samples/contract_failing.json')
$c = (Get-JsonArray $r)[0]
$rej = (@($c.rejections | Where-Object { $null -ne $_ } | ForEach-Object { [string]$_ }) -join ',')
Check 'contract failing: valid=false, all five rejections in condition order' ($r.ExitCode -eq 0 -and $c.valid -eq $false -and $rej -eq 'DishonestRegister,UnboundedUnits,MissingBottleneck,UnfundedTailRisk,MissingSunsetOrNesting') ('got ' + $rej)

# --- 5. edge cases --------------------------------------------------------------
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'tests/edge_cases.json')
$rep = (Get-JsonArray $r)[0]
$viols = @($rep.violations | Where-Object { $null -ne $_ })
Check 'edge_cases: counts valid=2 total=5 stripped=3 lawInflated=2 brokenRef=2 unfunded=1 boxShift=0 risk=10' ($r.ExitCode -eq 0 -and $rep.validClaims -eq 2 -and $rep.totalClaims -eq 5 -and $rep.strippedCount -eq 3 -and $rep.lawInflatedCount -eq 2 -and $rep.brokenReferenceCount -eq 2 -and $rep.unfundedCount -eq 1 -and $rep.boxShiftCount -eq 0 -and $rep.riskScore -eq 10 -and $viols.Count -eq 8)
$e2 = @($viols | Where-Object { $_.claimId -eq 'E2' })
$e3 = @($viols | Where-Object { $_.claimId -eq 'E3' })
$e4 = @($viols | Where-Object { $_.claimId -eq 'E4' })
Check 'edge_cases: E2 (1P, confidence 100, no units) gets StrippedUnits then LawInflatedAs1P' ($e2.Count -eq 2 -and (Get-Kinds $e2) -eq 'StrippedUnits,LawInflatedAs1P')
Check 'edge_cases: E3 (2L, confidence 100, no units) gets only StrippedUnits' ($e3.Count -eq 1 -and $e3[0].kind -eq 'StrippedUnits')
Check 'edge_cases: E4 (1P, confidence 120, blank unit) gets both checks' ($e4.Count -eq 2 -and (Get-Kinds $e4) -eq 'StrippedUnits,LawInflatedAs1P' -and $e4[1].confidence -eq 120)
Check 'edge_cases: E1 (confidence 99) and E5 (2P, confidence 100) are clean' (@($viols | Where-Object { $_.claimId -eq 'E1' -or $_.claimId -eq 'E5' }).Count -eq 0)
$br = @($viols | Where-Object { $_.kind -eq 'BrokenReference' })
Check 'edge_cases: one missing id used twice yields premiseId then conclusionId BrokenReference' ($br.Count -eq 2 -and $br[0].stepIndex -eq 2 -and $br[0].field -eq 'premiseId' -and $br[0].missingId -eq 'E404' -and $br[1].stepIndex -eq 2 -and $br[1].field -eq 'conclusionId' -and $br[1].missingId -eq 'E404')
$uf = @($viols | Where-Object { $_.kind -eq 'UnfundedLiability' })
Check 'edge_cases: blank capturer+absorber yields emptyUpsideCapturer,emptyLossAbsorber' ($uf.Count -eq 1 -and $uf[0].positionName -eq 'Blank both, funded' -and (Get-Reasons $uf[0]) -eq 'emptyUpsideCapturer+emptyLossAbsorber')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'tests/empty.json')
$rep = (Get-JsonArray $r)[0]
Check 'empty payload: f4_Then, zero violations, 0/0 claims, riskScore 0' ($r.ExitCode -eq 0 -and $rep.routedMode -eq 'f4_Then' -and @($rep.violations | Where-Object { $null -ne $_ }).Count -eq 0 -and $rep.validClaims -eq 0 -and $rep.totalClaims -eq 0 -and $rep.riskScore -eq 0)

# --- 6. error handling ----------------------------------------------------------
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'tests/bad_json.json')
Check 'bad JSON: exit 1, stderr JSON parse error, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'JSON parse error')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'tests/bad_schema.json')
Check 'bad schema: exit 1, stderr payload schema mismatch, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'payload schema mismatch')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'tests/does_not_exist.json')
Check 'missing file: exit 1, stderr cannot read file, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'cannot read file')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'samples/clean.json', 'tests/bad_json.json')
Check 'audit with one bad file: exit 1, no partial stdout' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'JSON parse error')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit')
Check 'audit without paths: exit 1, usage on stderr' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'Usage:')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean')
Check 'no arguments: exit 1, usage on stderr' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'Usage:')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'contract')
Check 'contract without path: exit 1, usage on stderr' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'Usage:')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'contract', 'samples/clean.json')
Check 'contract on a non-contract JSON: exit 1, contract schema mismatch' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'contract schema mismatch')

# --- summary --------------------------------------------------------------------
Write-Host ''
if ($script:failures.Count -eq 0) {
    Write-Host ('ALL ' + $script:checks + ' CHECKS PASSED')
    exit 0
} else {
    Write-Host ('FAILED ' + $script:failures.Count + ' OF ' + $script:checks + ' CHECKS: ' + ($script:failures -join '; '))
    exit 1
}
