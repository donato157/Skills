param(
    [Parameter(Mandatory = $true)]
    [string]$ProjectRoot
)

$ErrorActionPreference = "Stop"
$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
$PackageRoot = Split-Path -Parent $PSScriptRoot
$SourceSkills = Join-Path $PSScriptRoot ".agents\skills"
$TargetSkills = Join-Path $ProjectRoot ".agents\skills"

if (-not (Test-Path -LiteralPath $SourceSkills -PathType Container)) {
    throw "Curated skills folder not found: $SourceSkills"
}
New-Item -ItemType Directory -Path $TargetSkills -Force | Out-Null

$installed = 0
$skipped = 0
Get-ChildItem -LiteralPath $SourceSkills -Directory | ForEach-Object {
    $target = Join-Path $TargetSkills $_.Name
    if (Test-Path -LiteralPath $target) {
        Write-Warning "Preserving existing skill: $($_.Name)"
        $skipped++
    }
    else {
        Copy-Item -LiteralPath $_.FullName -Destination $target -Recurse
        Write-Host "Installed: $($_.Name)"
        $installed++
    }
}

$agentsSource = Join-Path $PSScriptRoot "AGENTS.md"
$agentsTarget = Join-Path $ProjectRoot "AGENTS.md"
if (Test-Path -LiteralPath $agentsTarget) {
    Write-Warning "AGENTS.md already exists. It was not overwritten; merge codex/AGENTS.md manually."
}
else {
    Copy-Item -LiteralPath $agentsSource -Destination $agentsTarget
    Write-Host "Installed AGENTS.md"
}

foreach ($file in @("SKILLS-ROUTER.md", "SKILLS-CATALOG.md", "BLENDER-3.3-COMPATIBILITY.md")) {
    $source = Join-Path $PackageRoot $file
    $target = Join-Path $ProjectRoot $file
    if ((Test-Path -LiteralPath $source) -and -not (Test-Path -LiteralPath $target)) {
        Copy-Item -LiteralPath $source -Destination $target
        Write-Host "Installed $file"
    }
    elseif (Test-Path -LiteralPath $target) {
        Write-Warning "Preserving existing $file"
    }
}

Write-Host ""
Write-Host "Installed skills: $installed"
Write-Host "Preserved existing skill folders: $skipped"
Write-Host "Reopen/reload Codex and check skill discovery."
