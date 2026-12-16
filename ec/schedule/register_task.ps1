# Register the EC Commentary daily cycle in Windows Task Scheduler.
# Default: dry-run at 08:30 local time. Use -Live to let the task post ready items;
# add -Approve to pass the human approval flag; add -Push to let it sync GitHub.
# Run once from an elevated PowerShell if you want the task registered.
param(
    [string]$Time = "08:30",
    [switch]$Live,
    [switch]$Approve,
    [switch]$Push,
    [string]$TaskName = "EC Commentary Daily"
)

$ErrorActionPreference = "Stop"
$scriptPath = Join-Path $PSScriptRoot "run_cycle.ps1"
$argLine = "-NoProfile -ExecutionPolicy Bypass -File `"$scriptPath`""
if ($Live) { $argLine += " -Live" }
if ($Approve) { $argLine += " -Approve" }
if ($Push) { $argLine += " -Push" }
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argLine
$trigger = New-ScheduledTaskTrigger -Daily -At $Time
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$description = "EC Commentary alpha cycle. Dry run unless -Live was passed at registration. Requires logged-in Firefox for live publishing."
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings -Description $description -Force | Out-Null
Write-Host "Registered '$TaskName' daily at $Time. Args: $argLine"
Write-Host "Dry run is the default; live requires -Live."
