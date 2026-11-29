<#
.SYNOPSIS
    Link this repository's skills into Codex's user skill directory.

.DESCRIPTION
    Codex 0.172 discovers both $CODEX_HOME/skills and ~/.agents/skills. This
    script manages one target to avoid duplicate skill names. Existing real
    directories (Codex system or installed skills) are never replaced.

    Default target: $env:CODEX_HOME\skills, otherwise ~/.codex\skills.

    Every skill is listed with the description declared in its SKILL.md
    frontmatter, together with its link status, so you can confirm exactly
    which skills are (or will be) linked.

.PARAMETER Apply
    Create missing junctions and remove stale ones. Without this switch the
    script only reports.

.PARAMETER Target
    Override the target skill directory.

.PARAMETER Source
    Override the skills source directory. Defaults to <repo>\skills, derived
    from this script's location.

.PARAMETER Force
    Replace an existing junction that points to a different location.

.PARAMETER Full
    Print full SKILL.md descriptions instead of truncating them.

.EXAMPLE
    .\scripts\link-codex-skills.ps1

.EXAMPLE
    .\scripts\link-codex-skills.ps1 -Apply
#>
[CmdletBinding()]
param(
    [switch]$Apply,
    [switch]$Force,
    [switch]$Full,
    [string]$Target,
    [string]$Source
)

$ErrorActionPreference = 'Stop'

# Descriptions longer than this are truncated unless -Full is given.
$DescriptionWidth = 100

$root = Split-Path -Parent $PSScriptRoot

# Default source is <repo>\skills (parent of this script's folder). Resolve here
# instead of a param default because $PSScriptRoot is empty in that context.
if (-not $Source) {
    $Source = Join-Path $root 'skills'
}
$sourceRoot = [IO.Path]::GetFullPath($Source)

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

function Get-SkillDescription {
    <#
    .SYNOPSIS
        Return the frontmatter description of a SKILL.md as a single line.
    .DESCRIPTION
        Handles inline values and YAML block scalars (>- | > | etc.). The file
        is read as UTF-8 because SKILL.md files are UTF-8 without BOM and
        Windows PowerShell would otherwise fall back to the ANSI code page.
    #>
    param([string]$Path)

    $lines = @(Get-Content -LiteralPath $Path -Encoding UTF8 -TotalCount 80 -ErrorAction SilentlyContinue)
    if ($lines.Count -lt 2 -or $lines[0].Trim() -ne '---') {
        return $null
    }

    $end = -1
    for ($i = 1; $i -lt $lines.Count; $i++) {
        if ($lines[$i].Trim() -eq '---') { $end = $i; break }
    }
    if ($end -lt 0) {
        return $null
    }

    for ($i = 1; $i -lt $end; $i++) {
        if ($lines[$i] -match '^description:\s*(.*)$') {
            $inline = $matches[1].Trim()

            # Block scalar: "description: >-", ">", "|", "|-", ...
            if ($inline -match '^[>|][+-]?$') {
                $parts = @()
                for ($j = $i + 1; $j -lt $end; $j++) {
                    $line = $lines[$j]
                    if ($line.Trim() -eq '') { continue }
                    if ($line -notmatch '^\s') { break }
                    $parts += $line.Trim()
                }
                return (($parts -join ' ') -replace '\s+', ' ').Trim()
            }

            # Inline scalar; drop surrounding quotes if present.
            return ($inline -replace '^["'']', '' -replace '["'']$', '').Trim()
        }
    }

    return $null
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

$results = New-Object System.Collections.Generic.List[object]

foreach ($skill in $skills) {
    $linkPath = Join-Path $Target $skill.Name
    $item = Get-Item -LiteralPath $linkPath -Force -ErrorAction SilentlyContinue
    $status = $null
    $conflictTarget = $null

    if (-not $item) {
        if ($Apply) {
            New-Item -ItemType Junction -Path $linkPath -Target $skill.FullName | Out-Null
            $status = 'linked'
        } else {
            $status = 'to-link'
        }
    } else {
        $linkTarget = Get-LinkTarget $item
        if ($linkTarget -and $linkTarget -ieq $skill.FullName) {
            $status = 'linked'
        } elseif ($item.LinkType) {
            if ($Apply -and $Force) {
                Remove-Item -LiteralPath $linkPath -Force
                New-Item -ItemType Junction -Path $linkPath -Target $skill.FullName | Out-Null
                $status = 'linked'
            } else {
                $status = 'conflict'
                $conflictTarget = $linkTarget
            }
        } else {
            $status = 'skipped'
        }
    }

    $description = Get-SkillDescription (Join-Path $skill.FullName 'SKILL.md')
    if ($description) {
        $description = $description -replace '\*\*', ''
    }

    $results.Add([pscustomobject]@{
        Name        = $skill.Name
        Status      = $status
        Target      = $conflictTarget
        Description = $description
    })
}

# Remove junctions owned by this repo whose source directory no longer exists.
$stale = @()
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

$linked = @($results | Where-Object { $_.Status -eq 'linked' })
$toLink = @($results | Where-Object { $_.Status -eq 'to-link' })
$conflicts = @($results | Where-Object { $_.Status -eq 'conflict' })
$skipped = @($results | Where-Object { $_.Status -eq 'skipped' })

$nameWidth = 16
foreach ($r in $results) {
    if ($r.Name.Length -gt $nameWidth) { $nameWidth = $r.Name.Length }
}

Write-Output "Codex skills target: $Target"
Write-Output "Source: $sourceRoot"
Write-Output ('Mode: ' + $(if ($Apply) { 'Apply' } else { 'Report only (use -Apply to create missing junctions)' }))
Write-Output ''
Write-Output "Skills ($($results.Count)):"

foreach ($r in $results) {
    $description = $r.Description
    if (-not $description) {
        $description = '(no description)'
    } elseif (-not $Full -and $description.Length -gt $DescriptionWidth) {
        $description = $description.Substring(0, $DescriptionWidth).TrimEnd() + '...'
    }

    $line = '  {0}  {1}  {2}' -f $r.Status.PadRight(8), $r.Name.PadRight($nameWidth), $description
    if ($r.Status -eq 'conflict' -and $r.Target) {
        $line += " -> $($r.Target)"
    }
    Write-Output $line
}

Write-Output ''
Write-Output ('Summary: linked {0} | to-link {1} | conflicts {2} | skipped {3} | stale {4}' -f `
    $linked.Count, $toLink.Count, $conflicts.Count, $skipped.Count, $stale.Count)

if ($stale.Count -gt 0) {
    Write-Output ''
    Write-Output 'Stale links (source removed):'
    $stale | ForEach-Object { Write-Output "  - $($_.Name)" }
}

if (-not $Apply -and ($toLink.Count + $conflicts.Count + $stale.Count) -gt 0) {
    Write-Output ''
    Write-Output 'Run with -Apply to create the to-link junctions.'
    exit 1
}

if ($Apply -and $conflicts.Count -gt 0) {
    Write-Output ''
    Write-Output 'Conflicts remain; rerun with -Force only after checking the targets.'
    exit 1
}

exit 0
