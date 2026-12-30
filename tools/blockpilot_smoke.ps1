# Optional local test connection only; this script does not alter the world.
param(
    [Parameter(Mandatory = $true)]
    [string] $InstanceDir
)
$ErrorActionPreference = "Stop"
$instance = (Resolve-Path -LiteralPath $InstanceDir).Path
$launcher = Join-Path $instance 'blockpilot\blockpilot.cmd'
if (-not (Test-Path -LiteralPath $launcher -PathType Leaf)) {
    throw "Blockpilot launcher not found. Start the correct Minecraft 1.21.1 NeoForge test instance first."
}
$repo = Split-Path -Parent $PSScriptRoot
$reportDirectory = Join-Path $repo 'build\test-reports'
New-Item -ItemType Directory -Force -Path $reportDirectory | Out-Null
$report = Join-Path $reportDirectory 'blockpilot-smoke.txt'
Push-Location -LiteralPath $instance
try {
    & $launcher "status; look; inv" | Tee-Object -FilePath $report
    if ($LASTEXITCODE -ne 0) {
        throw "Blockpilot smoke test failed (exit $LASTEXITCODE). Ensure a disposable test world is loaded."
    }
    Write-Host "Blockpilot responded. Report: $report"
} finally {
    Pop-Location
}
