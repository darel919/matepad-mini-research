$ErrorActionPreference = "Stop"
$Python = Get-Command python3 -ErrorAction SilentlyContinue
if (-not $Python) {
    $Python = Get-Command python -ErrorAction Stop
}
$Collector = Join-Path $PSScriptRoot "collect_readonly.py"
& $Python.Source $Collector @args
exit $LASTEXITCODE
