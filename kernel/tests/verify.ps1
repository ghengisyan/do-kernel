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
$repoDir = (Resolve-Path (Join-Path $kernelDir '..')).Path
if (-not $env:ELAN_HOME) {
    $siblingElan = Join-Path (Split-Path $repoDir -Parent) '.lean\elan'
    if (Test-Path $siblingElan) { $env:ELAN_HOME = $siblingElan }
}
if ($env:ELAN_HOME) { $env:Path = (Join-Path $env:ELAN_HOME 'bin') + ';' + $env:Path }
$leanCmd = Get-Command lean -ErrorAction SilentlyContinue
if (-not $leanCmd) {
    Write-Host '[FATAL] lean not found. Set ELAN_HOME to your elan directory and retry.'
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

function Get-CoordShapeError {
    param($Violations)
    $i = 0
    foreach ($v in @($Violations | Where-Object { $null -ne $_ })) {
        $actual = (@($v.PSObject.Properties.Name) | Sort-Object) -join ','
        if ($actual -ne 'detail,kind,subject') {
            return ('violation ' + $i + ' (' + [string]$v.kind + '): fields [' + $actual + '], expected [detail,kind,subject]')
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

$coordReportFields = (@('topic', 'asOf', 'routedMode', 'violations', 'holonCount',
    'contradictionCount', 'promiseCount', 'deyiCount', 'unassignedBuyerCount',
    'unassignedDefaultCount', 'unknownDeYiTestCount') | Sort-Object) -join ','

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

# --- 5. coordination layer ------------------------------------------------------
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord', 'samples/coordination_clean.json')
Check 'coord clean: exit 0, stderr empty' ($r.ExitCode -eq 0 -and $r.StdErr.Trim() -eq '') ('exit=' + $r.ExitCode + ' stderr=[' + $r.StdErr.Trim() + ']')
$c = Convert-JsonText $r.StdOut
Check 'coord clean: stdout is one report object with exactly the documented fields' ($r.StdOut.TrimStart().StartsWith('{') -and $null -ne $c -and (((@($c.PSObject.Properties.Name) | Sort-Object) -join ',') -eq $coordReportFields))
Check 'coord clean: f4_Then, zero findings, topic and asOf preserved' ($c.routedMode -eq 'f4_Then' -and @($c.violations | Where-Object { $null -ne $_ }).Count -eq 0 -and $c.topic -eq 'Regional Grid Buildout: Household Cost-Shift Audit (Dec 2026)' -and $c.asOf -eq '2026-12-16')
Check 'coord clean: holon=4 contradiction=2 promise=4 deyi=2 unassignedBuyer=0 unassignedDefault=0 unknownDeYi=1' ($c.holonCount -eq 4 -and $c.contradictionCount -eq 2 -and $c.promiseCount -eq 4 -and $c.deyiCount -eq 2 -and $c.unassignedBuyerCount -eq 0 -and $c.unassignedDefaultCount -eq 0 -and $c.unknownDeYiTestCount -eq 1)

$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord', 'samples/coordination_findings.json')
Check 'coord findings: exit 0, stderr empty (findings are a report, not an error)' ($r.ExitCode -eq 0 -and $r.StdErr.Trim() -eq '') ('exit=' + $r.ExitCode + ' stderr=[' + $r.StdErr.Trim() + ']')
$c = Convert-JsonText $r.StdOut
$cv = @($c.violations | Where-Object { $null -ne $_ })
Check 'coord findings: f6_Now, 25 findings, exact report fields' ($c.routedMode -eq 'f6_Now' -and $cv.Count -eq 25 -and (((@($c.PSObject.Properties.Name) | Sort-Object) -join ',') -eq $coordReportFields)) ('count=' + $cv.Count)
Check 'coord findings: every finding has exactly kind, subject, detail' ($null -eq (Get-CoordShapeError -Violations $cv)) ([string](Get-CoordShapeError -Violations $cv))
$expectedFindingsKinds = 'BlankHolonField,UnknownHolonReference,HolonCycle,HolonCycle,DuplicateHolonId,BlankContradictionField,InsufficientContradictionClaims,UnassignedBuyerOfLastResort,UnsupportedBuyerPerformance,UnknownClaimReference,UnknownHolonReference,UnknownHolonReference,BlankPromiseField,UnknownHolonReference,UnsupportedPromiseStatus,UnassignedDefaultLoss,UnsupportedPromiseStatus,IncompleteDeYiAssessment,UnsupportedDeYiVerdict,InconsistentFailureMode,InconsistentFailureMode,IncompleteDeYiAssessment,UnsupportedDeYiVerdict,InconsistentFailureMode,UnknownHolonReference'
Check 'coord findings: finding kinds in documented order (holons, contradictions, promises, deyi)' ((Get-Kinds $cv) -eq $expectedFindingsKinds) ('got ' + (Get-Kinds $cv))
Check 'coord findings: holon=8 contradiction=3 promise=4 deyi=3 unassignedBuyer=1 unassignedDefault=1 unknownDeYi=1' ($c.holonCount -eq 8 -and $c.contradictionCount -eq 3 -and $c.promiseCount -eq 4 -and $c.deyiCount -eq 3 -and $c.unassignedBuyerCount -eq 1 -and $c.unassignedDefaultCount -eq 1 -and $c.unknownDeYiTestCount -eq 1)
$cyc = @($cv | Where-Object { $_.kind -eq 'HolonCycle' })
Check 'coord findings: H4/H5 cycle reported once at H4, H6 self-constitution separate' ($cyc.Count -eq 2 -and $cyc[0].subject -eq 'H4' -and $cyc[0].detail -eq 'cycle: H4 -> H5 -> H4' -and $cyc[1].subject -eq 'H6' -and $cyc[1].detail -eq "self-constitution: 'H6' lists itself as a constituent") ('got ' + (($cyc | ForEach-Object { $_.subject + ':' + $_.detail }) -join ';'))
$x1 = @($cv | Where-Object { $_.subject -eq 'X1' })
Check 'coord findings: X1 gets blank basis, too-few claims, unassigned buyer, unsupported performance' ($x1.Count -eq 4 -and (Get-Kinds $x1) -eq 'BlankContradictionField,InsufficientContradictionClaims,UnassignedBuyerOfLastResort,UnsupportedBuyerPerformance') ('got ' + (Get-Kinds $x1))
$h1fs = @($cv | Where-Object { $_.kind -eq 'UnsupportedDeYiVerdict' -and $_.subject -eq 'H1:FunctionalSubstitution' })
Check 'coord findings: H1 functional-substitution Pass without counterfactual is flagged' ($h1fs.Count -eq 1 -and $h1fs[0].detail -eq 'outcome Pass requires a non-blank counterfactual') ('got ' + (($h1fs | ForEach-Object { $_.detail }) -join ';'))
Check 'coord findings: Unknown FS outcome is not a verdict failure and does not ground FunctionalDrift' (@($cv | Where-Object { $_.kind -eq 'UnsupportedDeYiVerdict' -and $_.subject -eq 'H2:FunctionalSubstitution' }).Count -eq 0 -and @($cv | Where-Object { $_.kind -eq 'InconsistentFailureMode' -and $_.subject -eq 'H2' -and $_.detail -match 'FunctionalDrift.*got Unknown' }).Count -eq 1)
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'audit', 'samples/coordination_findings.json')
$rep = (Get-JsonArray $r)[0]
Check 'audit ignores coordination: findings payload still audits core to f4_Then, riskScore 0, claims 4/4' ($r.ExitCode -eq 0 -and $rep.routedMode -eq 'f4_Then' -and $rep.riskScore -eq 0 -and $rep.validClaims -eq 4 -and $rep.totalClaims -eq 4)

$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord', 'tests/coord_edge_cases.json')
Check 'coord edge: exit 0, stderr empty' ($r.ExitCode -eq 0 -and $r.StdErr.Trim() -eq '') ('exit=' + $r.ExitCode + ' stderr=[' + $r.StdErr.Trim() + ']')
$c = Convert-JsonText $r.StdOut
$cv = @($c.violations | Where-Object { $null -ne $_ })
Check 'coord edge: f6_Now, 27 findings, exact report fields' ($c.routedMode -eq 'f6_Now' -and $cv.Count -eq 27 -and (((@($c.PSObject.Properties.Name) | Sort-Object) -join ',') -eq $coordReportFields)) ('count=' + $cv.Count)
Check 'coord edge: every finding has exactly kind, subject, detail' ($null -eq (Get-CoordShapeError -Violations $cv)) ([string](Get-CoordShapeError -Violations $cv))
$expectedEdgeKinds = 'BlankCoordinationField,BlankHolonField,BlankHolonField,DuplicateHolonId,UnsupportedBuyerPerformance,UnassignedBuyerOfLastResort,DuplicateContradictionId,UnsupportedPromiseStatus,UnsupportedPromiseStatus,UnsupportedPromiseStatus,UnassignedDefaultLoss,BlankPromiseField,DuplicatePromiseId,BlankPromiseField,BlankPromiseField,UnsupportedDeYiVerdict,UnsupportedDeYiVerdict,UnsupportedDeYiVerdict,UnsupportedDeYiVerdict,InconsistentFailureMode,InconsistentFailureMode,InconsistentFailureMode,InconsistentFailureMode,InconsistentFailureMode,IncompleteDeYiAssessment,DuplicateDeYiAssessment,BlankDeYiField'
Check 'coord edge: finding kinds in documented order' ((Get-Kinds $cv) -eq $expectedEdgeKinds) ('got ' + (Get-Kinds $cv))
Check 'coord edge: holon=5 contradiction=5 promise=10 deyi=5 unassignedBuyer=1 unassignedDefault=1 unknownDeYi=10' ($c.holonCount -eq 5 -and $c.contradictionCount -eq 5 -and $c.promiseCount -eq 10 -and $c.deyiCount -eq 5 -and $c.unassignedBuyerCount -eq 1 -and $c.unassignedDefaultCount -eq 1 -and $c.unknownDeYiTestCount -eq 10)
Check 'coord edge: blank-id holon and blank De-Yi holonId fall back to indexed subjects' (@($cv | Where-Object { $_.kind -eq 'BlankHolonField' -and $_.subject -eq 'holons[3]' }).Count -eq 2 -and @($cv | Where-Object { $_.kind -eq 'BlankDeYiField' -and $_.subject -eq 'deyi[4]' }).Count -eq 1)
$x0 = @($cv | Where-Object { $_.subject -eq 'X0' })
Check 'coord edge: Unknown resolution and Deferred resolution are clean; duplicate X0 only trips duplicate id' ($x0.Count -eq 1 -and $x0[0].kind -eq 'DuplicateContradictionId' -and @($cv | Where-Object { $_.subject -eq 'X1' }).Count -eq 0 -and @($cv | Where-Object { $_.subject -eq 'X2' }).Count -eq 1 -and @($cv | Where-Object { $_.subject -eq 'X3' }).Count -eq 1)
Check 'coord edge: Issued-with-evidence, Unknown status and Defaulted-with-residual-bearer are clean' (@($cv | Where-Object { $_.subject -eq 'P0' -and $_.kind -ne 'DuplicatePromiseId' }).Count -eq 0 -and @($cv | Where-Object { $_.subject -eq 'P2' }).Count -eq 0 -and @($cv | Where-Object { $_.subject -eq 'P6' }).Count -eq 0 -and @($cv | Where-Object { $_.subject -eq 'P4' -and $_.detail -eq 'status Redeemed requires a non-blank outcomeBasis' }).Count -eq 1)
$h1modes = @($cv | Where-Object { $_.kind -eq 'InconsistentFailureMode' -and $_.subject -eq 'H1' })
Check 'coord edge: all four failure modes against Unknown outcomes are inconsistent (got Unknown)' ($h1modes.Count -eq 4 -and @($h1modes | Where-Object { $_.detail -match 'got Unknown' }).Count -eq 4)
$h2v = @($cv | Where-Object { $_.kind -eq 'UnsupportedDeYiVerdict' -and $_.subject -like 'H2:*' })
Check 'coord edge: each non-Unknown H2 test is missing exactly one support element' ($h2v.Count -eq 4 -and $h2v[0].subject -eq 'H2:FunctionalSubstitution' -and $h2v[0].detail -eq 'outcome Pass requires a non-blank counterfactual' -and $h2v[1].detail -eq 'outcome Partial requires a non-blank basis' -and $h2v[2].detail -eq 'outcome Partial requires at least one non-blank indicator' -and $h2v[3].detail -eq 'outcome Partial requires at least one non-blank evidenceRef') ('got ' + (($h2v | ForEach-Object { $_.subject + '=' + $_.detail }) -join ';'))
$h0inc = @($cv | Where-Object { $_.kind -eq 'IncompleteDeYiAssessment' -and $_.subject -eq 'H0' })
Check 'coord edge: missing core tests are listed in canonical order' ($h0inc.Count -eq 1 -and $h0inc[0].detail -eq 'missing required core tests: UpwardAccountability, Nesting') ('got ' + (($h0inc | ForEach-Object { $_.detail }) -join ';'))
Check 'coord edge: blank asOf and duplicate De-Yi assessment are flagged' (@($cv | Where-Object { $_.kind -eq 'BlankCoordinationField' }).Count -eq 1 -and @($cv | Where-Object { $_.kind -eq 'DuplicateDeYiAssessment' -and $_.subject -eq 'H2' }).Count -eq 1)

# --- 6. edge cases --------------------------------------------------------------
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

# --- 7. error handling ----------------------------------------------------------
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
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord')
Check 'coord without path: exit 1, usage on stderr, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'Usage:')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord', 'samples/clean.json')
Check 'coord on a payload without coordination: exit 1, no coordination section, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'payload has no coordination section')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord', 'tests/coord_bad_schema.json')
Check 'coord bad schema: exit 1, payload schema mismatch, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'payload schema mismatch')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord', 'tests/bad_json.json')
Check 'coord bad JSON: exit 1, JSON parse error, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'JSON parse error')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord', 'tests/does_not_exist.json')
Check 'coord missing file: exit 1, cannot read file, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'cannot read file')
$r = Invoke-Lean -LeanArgs @('--run', 'ECKernel.lean', 'coord', 'samples/coordination_clean.json', 'samples/clean.json')
Check 'coord with an extra path: exit 1, usage on stderr, stdout empty' ($r.ExitCode -eq 1 -and $r.StdOut.Trim() -eq '' -and $r.StdErr -match 'Usage:')

# --- summary --------------------------------------------------------------------
Write-Host ''
if ($script:failures.Count -eq 0) {
    Write-Host ('ALL ' + $script:checks + ' CHECKS PASSED')
    exit 0
} else {
    Write-Host ('FAILED ' + $script:failures.Count + ' OF ' + $script:checks + ' CHECKS: ' + ($script:failures -join '; '))
    exit 1
}
