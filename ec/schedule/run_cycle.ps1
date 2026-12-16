# EC Commentary — scheduled cycle runner (alpha)
# Default is a dry run: watch feeds, dry-run publish, do not post or push.
# Add -Live to post ready items; add -Approve for human approval; add -Push to commit/push.
param(
    [switch]$Live,
    [switch]$Approve,
    [switch]$Push,
    [switch]$NoSync
)

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $repo
$logDir = Join-Path $repo "ec\var"
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$logFile = Join-Path $logDir ("cycle-{0}.log" -f (Get-Date -Format "yyyyMMdd"))
$argsList = @("ec\scripts\ec_pipeline.py", "run")
if ($Live) { $argsList += "--live" }
if ($Approve) { $argsList += "--approve" }
if ($Push -or (-not $NoSync -and $Live)) { $argsList += "--sync" }
$line = "[{0}] EC cycle: python {1}" -f (Get-Date -Format o), ($argsList -join " ")
Write-Host $line
Add-Content -Path $logFile -Value $line -Encoding UTF8
& python @argsList 2>&1 | ForEach-Object { $_; Add-Content -Path $logFile -Value $_ -Encoding UTF8 }
exit $LASTEXITCODE
