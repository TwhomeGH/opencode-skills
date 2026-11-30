# Discover installed or source-checkout changelogkit instances.
#
# Output is JSON on stdout; diagnostics go to stderr. The caller must use the
# selected command rather than assuming that `python` on PATH owns the package.
[CmdletBinding()]
param(
    [string]$ChangelogkitSrc = $env:CHANGELOGKIT_SRC
)

$ErrorActionPreference = "Stop"
$oldEncoding = [Console]::OutputEncoding
[Console]::OutputEncoding = [Text.Encoding]::UTF8

function Get-Version {
    param([string]$Text)
    $match = [regex]::Match([string]$Text, "\d+\.\d+\.\d+")
    if ($match.Success) { return $match.Value }
    return $null
}

function Invoke-Probe {
    param(
        [string]$Command,
        [string[]]$Arguments,
        [hashtable]$Environment = @{}
    )

    $saved = @{}
    foreach ($key in $Environment.Keys) {
        $saved[$key] = [Environment]::GetEnvironmentVariable($key)
        [Environment]::SetEnvironmentVariable($key, [string]$Environment[$key])
    }
    try {
        $output = & $Command @Arguments --version 2>&1 | Out-String
        $code = if ($null -eq $LASTEXITCODE) { 0 } else { $LASTEXITCODE }
        $version = Get-Version $output
        return [ordered]@{
            valid = ($code -eq 0 -and $null -ne $version)
            version = $version
            output = $output.Trim()
            exitCode = $code
        }
    }
    catch {
        return [ordered]@{
            valid = $false
            version = $null
            output = $_.Exception.Message
            exitCode = -1
        }
    }
    finally {
        foreach ($key in $saved.Keys) {
            [Environment]::SetEnvironmentVariable($key, $saved[$key])
        }
    }
}

$candidates = [System.Collections.ArrayList]::new()
$notes = [System.Collections.ArrayList]::new()

function Add-Candidate {
    param(
        [string]$Kind,
        [string]$Label,
        [string]$Command,
        [string[]]$Arguments,
        [hashtable]$Environment,
        [string]$Python
    )
    $probe = Invoke-Probe -Command $Command -Arguments $Arguments -Environment $Environment
    $candidate = [ordered]@{
        kind = $Kind
        label = $Label
        command = $Command
        args = @($Arguments)
        env = if ($Environment.Count) { $Environment } else { $null }
        python = $Python
        version = $probe.version
        valid = $probe.valid
        output = $probe.output
    }
    [void]$candidates.Add($candidate)
}

if ($ChangelogkitSrc) {
    $sourceRoot = [IO.Path]::GetFullPath($ChangelogkitSrc)
    $cli = Join-Path $sourceRoot "src\changelogkit\cli.py"
    if (Test-Path $cli) {
        $sourceEnv = @{ PYTHONPATH = (Join-Path $sourceRoot "src") }
        Add-Candidate -Kind "source" -Label "CHANGELOGKIT_SRC" -Command "python" `
            -Arguments @("-m", "changelogkit") -Environment $sourceEnv -Python "python"
    }
    else {
        [void]$notes.Add("CHANGELOGKIT_SRC is set but src/changelogkit/cli.py was not found: $sourceRoot")
    }
}

$seen = @{}
foreach ($line in (& where.exe changelogkit 2>$null)) {
    $path = $line.Trim()
    if (!$path -or $seen.ContainsKey($path)) { continue }
    $seen[$path] = $true
    Add-Candidate -Kind "console" -Label "PATH" -Command $path `
        -Arguments @() -Environment @{} -Python $null
}

$versions = @()
try {
    $listed = & py -0p 2>$null | Out-String
    foreach ($line in $listed -split "`r?`n") {
        $match = [regex]::Match($line, "-V:(\d+\.\d+)")
        if ($match.Success) { $versions += $match.Groups[1].Value }
    }
}
catch {
    [void]$notes.Add("py launcher is not available.")
}

foreach ($version in ($versions | Select-Object -Unique)) {
    $python = $null
    try {
        $python = (& py "-V:$version" -c "import sys; print(sys.executable)" 2>$null | Out-String).Trim()
    }
    catch { }
    Add-Candidate -Kind "py" -Label "py -V:$version" -Command "py" `
        -Arguments @("-V:$version", "-m", "changelogkit") -Environment @{} -Python $python
}

$currentPython = Get-Command python -ErrorAction SilentlyContinue
if ($currentPython) {
    Add-Candidate -Kind "python" -Label "python -m" -Command "python" `
        -Arguments @("-m", "changelogkit") -Environment @{} -Python $currentPython.Source
}

$valid = @($candidates | Where-Object { $_.valid })
$selected = $null
if ($valid.Count) {
    $sourceCandidate = $valid | Where-Object { $_.kind -eq "source" } | Select-Object -First 1
    if ($sourceCandidate) {
        $selected = $sourceCandidate
    }
    else {
        $selected = $valid |
            Sort-Object @{ Expression = { [version]$_.version }; Descending = $true },
                        @{ Expression = { if ($_.kind -eq "console") { 0 } elseif ($_.kind -eq "py") { 1 } else { 2 } } } |
            Select-Object -First 1
    }
}

if ($valid.Count -gt 1) {
    [void]$notes.Add("Multiple valid changelogkit installations found; selected one. Keep the selected interpreter/command for the whole task.")
}
if (!$selected) {
    [void]$notes.Add("No valid changelogkit installation found. Install one or provide CHANGELOGKIT_SRC.")
}

$result = [ordered]@{
    schema = 1
    selected = $selected
    candidates = @($candidates)
    notes = @($notes)
}
$result | ConvertTo-Json -Depth 8

[Console]::OutputEncoding = $oldEncoding
