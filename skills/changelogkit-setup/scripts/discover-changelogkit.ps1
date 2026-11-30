# Windows wrapper for the cross-platform discovery script.
# All discovery logic lives in discover_changelogkit.py.
$ErrorActionPreference = "Stop"
$script = Join-Path $PSScriptRoot "discover_changelogkit.py"
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $script @args
} else {
    & python $script @args
}
exit $LASTEXITCODE
