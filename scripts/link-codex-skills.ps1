<#
.SYNOPSIS
    Link this repository's skills into Codex's user skill directory.

.DESCRIPTION
    Codex 0.172 discovers both $CODEX_HOME/skills and ~/.agents/skills. This
    script manages one target to avoid duplicate skill names. Existing real
    directories (Codex system or installed skills) are never replaced.

    Default target: $env:CODEX_HOME\skills, otherwise ~/.codex\skills.

.PARAMETER Apply
    Create missing junctions and remove stale ones. Without this switch the
    script only reports.

.PARAMETER Target
    Override the target skill directory.

.PARAMETER Force
    Replace an existing junction that points to a different location.

.EXAMPLE
    .\scripts\link-codex-skills.ps1

.EXAMPLE
    .\scripts\link-codex-skills.ps1 -Apply
#>
[CmdletBinding()]
param(
    [switch]$Apply,
    [switch]$Force,
    [string]$Target
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$sourceRoot = Join-Path $root 'skills'

if (-not $Target) {
    $Target = if ($env:CODEX_HOME) {
        Join-Path $env:CODEX_HOME 'skills'
    } else {
        Join-Path $HOME '.codex\skills'
    }
}
$Target = [IO.Path]::GetFullPath($Target)

function Get-LinkTarget {
    param([System.IO.FileSystemInfo]$Item)

    if (-not $Item.LinkType) {
        return $null
    }
    $value = $Item.Target
    if ($value -is [array]) {
        $value = $value[0]
    }
    if (-not $value) {
        return $null
    }
    return [IO.Path]::GetFullPath(($value -replace '^\\\\\?\\', ''))
}

if (-not (Test-Path -LiteralPath $sourceRoot)) {
    Write-Error "Skills directory not found: $sourceRoot"
    exit 1
}

if (-not (Test-Path -LiteralPath $Target)) {
    if ($Apply) {
        New-Item -ItemType Directory -Path $Target -Force | Out-Null
    } else {
        Write-Output "Target does not exist: $Target"
        Write-Output 'Run with -Apply to create it.'
        exit 1
    }
}

$skills = @(
    Get-ChildItem -LiteralPath $sourceRoot -Directory |
        Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') } |
        Sort-Object Name
)

$linked = @()
$missing = @()
$conflicts = @()
$skipped = @()
$stale = @()

foreach ($skill in $skills) {
    $linkPath = Join-Path $Target $skill.Name
    $item = Get-Item -LiteralPath $linkPath -Force -ErrorAction SilentlyContinue

    if (-not $item) {
        $missing += $skill
        if ($Apply) {
            New-Item -ItemType Junction -Path $linkPath -Target $skill.FullName | Out-Null
            $linked += $skill
            $missing = @($missing | Where-Object { $_.Name -ne $skill.Name })
        }
        continue
    }

    $linkTarget = Get-LinkTarget $item
    if ($linkTarget -and $linkTarget -ieq $skill.FullName) {
        $linked += $skill
        continue
    }

    if ($item.LinkType) {
        if ($Apply -and $Force) {
            Remove-Item -LiteralPath $linkPath -Force
            New-Item -ItemType Junction -Path $linkPath -Target $skill.FullName | Out-Null
            $linked += $skill
        } else {
            $conflicts += [pscustomobject]@{
                Name   = $skill.Name
                Target = $linkTarget
            }
        }
    } else {
        $skipped += $skill
    }
}

# Remove junctions owned by this repo whose source directory no longer exists.
$sourcePrefix = $sourceRoot.TrimEnd('\') + '\'
foreach ($item in @(Get-ChildItem -LiteralPath $Target -Force | Where-Object LinkType)) {
    $linkTarget = Get-LinkTarget $item
    if (-not $linkTarget) {
        continue
    }
    if (-not $linkTarget.StartsWith($sourcePrefix, [StringComparison]::OrdinalIgnoreCase)) {
        continue
    }
    $sourceName = Split-Path -Leaf $linkTarget
    if (Test-Path -LiteralPath (Join-Path $sourceRoot $sourceName)) {
        continue
    }
    $stale += $item
    if ($Apply) {
        Remove-Item -LiteralPath $item.FullName -Force
    }
}

Write-Output "Codex skills target: $Target"
Write-Output "Source: $sourceRoot"
Write-Output ''
Write-Output "Linked: $($linked.Count)"
Write-Output "Missing: $($missing.Count)"
Write-Output "Conflicts: $($conflicts.Count)"
Write-Output "Skipped (real directories): $($skipped.Count)"
Write-Output "Stale links: $($stale.Count)"

if ($missing.Count -gt 0) {
    Write-Output ''
    Write-Output 'Missing:'
    $missing | ForEach-Object { Write-Output "  - $($_.Name)" }
}
if ($conflicts.Count -gt 0) {
    Write-Output ''
    Write-Output 'Conflicts:'
    $conflicts | ForEach-Object { Write-Output "  - $($_.Name) -> $($_.Target)" }
}
if ($skipped.Count -gt 0) {
    Write-Output ''
    Write-Output 'Skipped (not replaced):'
    $skipped | ForEach-Object { Write-Output "  - $($_.Name)" }
}
if ($stale.Count -gt 0) {
    Write-Output ''
    Write-Output 'Stale links:'
    $stale | ForEach-Object { Write-Output "  - $($_.Name)" }
}

if (-not $Apply -and ($missing.Count + $conflicts.Count + $stale.Count) -gt 0) {
    Write-Output ''
    Write-Output 'Run with -Apply to create missing junctions.'
    exit 1
}

if ($Apply -and $conflicts.Count -gt 0) {
    Write-Output ''
    Write-Output 'Conflicts remain; rerun with -Force only after checking the targets.'
    exit 1
}

exit 0
