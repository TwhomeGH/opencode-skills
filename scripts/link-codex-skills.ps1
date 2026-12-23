<#
.SYNOPSIS
    Audit Codex skill locations. Apply only creates missing junctions.
.DESCRIPTION
    Read-only by default. Never deletes entries, follows backups recursively,
    replaces competing links or changes a real directory. A local NOTICE is a
    provenance hint, not proof of the publisher.
.PARAMETER Target
    Skill directory. Defaults to the Codex home skills directory.
.PARAMETER Source
    Source skills directory in this repository.
.PARAMETER AdditionalRoot
    Other discovery roots to compare by declared skill name. Defaults to
    the user agents skills directory only when Target is omitted.
.PARAMETER Json
    Emit a single inventory document. Exit 1 means attention is needed.
.PARAMETER Full
    Show untruncated descriptions in text mode.
.PARAMETER Apply
    Add missing links after a clean preflight. Existing entries are immutable.
.EXAMPLE
    .\scripts\link-codex-skills.ps1 -Json
#>
[CmdletBinding()]
param(
    [switch]$Apply,
    [switch]$Full,
    [switch]$Json,
    [string]$Target,
    [string]$Source,
    [string[]]$AdditionalRoot
)

$ErrorActionPreference = 'Stop'
if (-not $Source) { $Source = Join-Path (Split-Path -Parent $PSScriptRoot) 'skills' }
if (-not $Target) {
    $codex = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
    $Target = Join-Path $codex 'skills'
    if (-not $PSBoundParameters.ContainsKey('AdditionalRoot')) {
        $AdditionalRoot = @(Join-Path $HOME '.agents\skills')
    }
}

function Get-InventoryPath([string]$Path) {
    $resolved = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path)
    return [IO.Path]::GetFullPath($resolved).TrimEnd('\','/')
}

function Get-SkillName([string]$Directory) {
    $file = Join-Path $Directory 'SKILL.md'
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { return }
    $lines = @(Get-Content -LiteralPath $file -Encoding UTF8 -TotalCount 80)
    if ($lines[0] -ne '---') { return }
    for ($i = 1; $i -lt $lines.Count; $i++) {
        if ($lines[$i] -match '^---\s*$') { break }
        if ($lines[$i] -match '^name:\s*["'']?([a-zA-Z0-9._-]+)["'']?\s*(?:#.*)?$') {
            return $matches[1]
        }
    }
}

function Get-InventoryLink($Item) {
    $raw = @($Item.Target)[0]
    if (-not $raw) { return }
    $raw = $raw -replace '^\\\\\?\\', ''
    if (-not [IO.Path]::IsPathRooted($raw)) {
        $raw = Join-Path (Split-Path -Parent $Item.FullName) $raw
    }
    return [IO.Path]::GetFullPath($raw).TrimEnd('\','/')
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

function Get-InventoryRow($Item, $Scope, $SourceRoot) {
    $path = $Item.FullName
    $link = $null
    $id = $null
    $kind = 'file'
    if ($Item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        $link = Get-InventoryLink $Item
        $kind = 'foreign-link'
        if (-not $link) { $kind = 'unknown-link' }
        elseif (-not (Test-Path -LiteralPath $link)) {
            $kind = if ((Split-Path -Parent $link) -eq $SourceRoot) { 'stale' } else { 'broken' }
        } elseif ($Item.PSIsContainer) {
            $id = Get-SkillName $path
            if ($Item.LinkType -eq 'Junction' -and $link -eq (Join-Path $SourceRoot $Item.Name)) {
                $kind = if ($id -ceq $Item.Name) { 'linked' } else { 'invalid-link' }
            }
        }
    } elseif ($Item.PSIsContainer) {
        $id = Get-SkillName $path
        if ($Scope -eq 'system') { $kind = 'system' }
        elseif ($id) {
            $kind = if (Test-Path -LiteralPath (Join-Path $path 'NOTICE.txt')) { 'external-candidate' } else { 'unmanaged' }
        } elseif (Test-Path -LiteralPath (Join-Path $path 'SKILL.md')) { $kind = 'invalid' }
        elseif (Get-ChildItem -LiteralPath $path -Force | Select-Object -First 1) { $kind = 'other' }
        else { $kind = 'empty' }
    }
    [pscustomobject]@{ Scope=$Scope; Kind=$kind; Name=$Item.Name; Id=$id; Path=$path; Link=$link }
}

function Get-SkillInventory {
    $rows = @(
        foreach ($location in $locations) {
            if (-not (Test-Path -LiteralPath $location.Path -PathType Container)) { continue }
            foreach ($item in Get-ChildItem -LiteralPath $location.Path -Force) {
                if ($item.Name -eq '.system' -and $item.PSIsContainer -and
                    -not ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                    foreach ($system in Get-ChildItem -LiteralPath $item.FullName -Directory -Force) {
                        Get-InventoryRow $system 'system' $sourceRoot
                    }
                } else {
                    Get-InventoryRow $item $location.Scope $sourceRoot
                }
            }
        }
    )
    $duplicates = @($rows | Where-Object Id | Group-Object Id | Where-Object Count -gt 1 |
        ForEach-Object { [pscustomobject]@{ Id=$_.Name; Paths=@($_.Group.Path) } })
    $plan = @(
        foreach ($skill in $sources) {
            $matchesByPath = @($rows | Where-Object { $_.Scope -eq 'target' -and $_.Name -eq $skill.Name })
            $matchesByName = @($rows | Where-Object { $_.Id -eq $skill.Name })
            $status = if (-not $skill.Valid) { 'invalid-source' }
                elseif ($matchesByPath.Count -and $matchesByPath[0].Kind -ne 'linked') { 'conflict' }
                elseif ($matchesByName.Count -gt 1) { 'duplicate' }
                elseif ($matchesByPath.Count) { 'linked' }
                elseif ($matchesByName.Count) { 'elsewhere' }
                else { 'to-link' }
            [pscustomobject]@{ Name=$skill.Name; Status=$status; Source=$skill.Path; Description=$skill.Description }
        }
    )
    $parent = Split-Path -Parent $Target
    $prefix = (Split-Path -Leaf $Target) + '-backup-'
    $backups = @(
        if (Test-Path -LiteralPath $parent -PathType Container) {
            Get-ChildItem -LiteralPath $parent -Directory -Force |
                Where-Object { $_.Name.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase) } |
                ForEach-Object { [pscustomobject]@{ Path=$_.FullName; LinkType=$_.LinkType } }
        }
    )
    $blocked = @($plan | Where-Object Status -in 'invalid-source','conflict','duplicate')
    $broken = @($rows | Where-Object Kind -in 'stale','broken','invalid-link','unknown-link','invalid')
    [pscustomobject]@{
        Source=$sourceRoot; Target=$Target; Roots=$locations; Plan=$plan; Entries=$rows
        Duplicates=$duplicates; Backups=$backups
        Blocked=($blocked.Count -gt 0 -or $duplicates.Count -gt 0)
        Summary=[pscustomobject]@{
            Linked=@($plan | Where-Object Status -eq 'linked').Count
            Missing=@($plan | Where-Object Status -eq 'to-link').Count
            Elsewhere=@($plan | Where-Object Status -eq 'elsewhere').Count
            Conflicts=$blocked.Count; Broken=$broken.Count; Duplicates=$duplicates.Count; Backups=$backups.Count
        }
    }
}

$sourceRoot = Get-InventoryPath $Source
$Target = Get-InventoryPath $Target
if (-not $Target -or -not $sourceRoot -or $sourceRoot -eq $Target) { throw 'Invalid source or target' }
$locations = @([pscustomobject]@{Path=$Target; Scope='target'})
foreach ($extra in $AdditionalRoot) {
    $path = Get-InventoryPath $extra
    if ($path -and $path -notin $locations.Path) {
        $locations += [pscustomobject]@{Path=$path; Scope='additional'}
    }
}
$sources = @(
    foreach ($dir in Get-ChildItem -LiteralPath $sourceRoot -Directory | Sort-Object Name) {
        $file = Join-Path $dir.FullName 'SKILL.md'
        $description = Get-SkillDescription $file
        $valid = ($dir.Name -match '^[a-z0-9]+(-[a-z0-9]+)*$' -and
            -not ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint) -and
            $description -and (Get-SkillName $dir.FullName) -ceq $dir.Name)
        [pscustomobject]@{Name=$dir.Name; Path=$dir.FullName; Valid=$valid; Description=$description}
    }
)
if (-not $sources.Count) { throw "No skill directories in $sourceRoot" }
$report = Get-SkillInventory
if ($Apply -and -not $report.Blocked -and $report.Summary.Missing) {
    if (-not (Test-Path -LiteralPath $Target)) { [IO.Directory]::CreateDirectory($Target) | Out-Null }
    foreach ($entry in $report.Plan | Where-Object Status -eq 'to-link') {
        $dest = Join-Path $Target $entry.Name
        if (Test-Path -LiteralPath $dest) { throw "Target appeared: $dest" }
        New-Item -ItemType Junction -Path $dest -Target $entry.Source | Out-Null
    }
    $report = Get-SkillInventory
}
if ($Json) {
    $report | ConvertTo-Json -Depth 6
} else {
    "Source: $sourceRoot"
    "Target: $Target"
    foreach ($entry in $report.Plan) {
        $description = [string]$entry.Description
        if (-not $Full -and $description.Length -gt 100) { $description = $description.Substring(0,100) + '...' }
        '  {0,-14} {1,-32} {2}' -f $entry.Status,$entry.Name,$description
    }
    foreach ($row in $report.Entries | Where-Object Kind -ne 'linked') {
        "  [$($row.Scope)/$($row.Kind)] $($row.Path) $($row.Link)"
    }
    foreach ($duplicate in $report.Duplicates) { "Duplicate $($duplicate.Id): $($duplicate.Paths -join ', ')" }
    foreach ($backup in $report.Backups) { "Backup candidate: $($backup.Path)" }
    "Summary: $($report.Summary)"
    if ($report.Blocked) { 'Resolve conflicts before applying. No replacement or cleanup is performed.' }
}
if ($report.Blocked -or $report.Summary.Missing -or $report.Summary.Broken) { exit 1 }
exit 0
