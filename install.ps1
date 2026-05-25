# NeuroTarget installer for Claude Code and Codex CLI (Windows / PowerShell).
#
# Usage:
#   irm https://raw.githubusercontent.com/Mondlak1/neurotarget/main/install.ps1 | iex
#
# Installs:
#   $env:USERPROFILE\.neurotarget\                    — shared tools, KB
#   $env:USERPROFILE\.claude\skills\neurotarget\
#   $env:USERPROFILE\.claude\skills\dopaminemaxxing\
#   $env:USERPROFILE\.codex\skills\neurotarget\       (if Codex present)
#   $env:USERPROFILE\.codex\skills\dopaminemaxxing\   (if Codex present)

$ErrorActionPreference = 'Stop'

$RepoUrl     = if ($env:NEUROTARGET_REPO) { $env:NEUROTARGET_REPO } else { 'https://github.com/Mondlak1/neurotarget.git' }
$InstallDir  = if ($env:NEUROTARGET_HOME) { $env:NEUROTARGET_HOME } else { Join-Path $env:USERPROFILE '.neurotarget' }
$Skills      = @('neurotarget', 'dopaminemaxxing')

Write-Host "-> NeuroTarget installer"
Write-Host "   repo:   $RepoUrl"
Write-Host "   shared: $InstallDir`n"

# Refresh shared install
if (Test-Path (Join-Path $InstallDir '.git')) {
    Write-Host "-> Updating existing install at $InstallDir"
    Push-Location $InstallDir
    try { git pull --ff-only } finally { Pop-Location }
} else {
    if (Test-Path $InstallDir) { Remove-Item -Recurse -Force $InstallDir }
    Write-Host "-> Cloning to $InstallDir"
    git clone --depth 1 $RepoUrl $InstallDir
}

function Install-Skill {
    param([string]$AgentRoot, [string]$SkillName)
    $src = Join-Path $InstallDir "skills\$SkillName"
    $dst = Join-Path $AgentRoot "skills\$SkillName"

    if (-not (Test-Path $src)) {
        Write-Host "   ! skipping $SkillName -- not found in repo"
        return
    }
    New-Item -ItemType Directory -Force -Path $dst | Out-Null
    Copy-Item -Recurse -Force (Join-Path $src '*') $dst
    Write-Host "   + $dst"
}

$claudeRoot = Join-Path $env:USERPROFILE '.claude'
if (Test-Path $claudeRoot) {
    Write-Host "-> Installing for Claude Code"
    foreach ($s in $Skills) { Install-Skill -AgentRoot $claudeRoot -SkillName $s }
} else {
    Write-Host "-> Claude Code not detected (no $claudeRoot) -- skipping"
}

$codexRoot = Join-Path $env:USERPROFILE '.codex'
if (Test-Path $codexRoot) {
    Write-Host "-> Installing for Codex CLI"
    foreach ($s in $Skills) { Install-Skill -AgentRoot $codexRoot -SkillName $s }
} else {
    Write-Host "-> Codex CLI not detected (no $codexRoot) -- skipping"
}

# Python deps (best-effort)
if (Get-Command pip -ErrorAction SilentlyContinue) {
    Write-Host "-> Installing Python deps (requests, opencv-python)"
    try {
        pip install --quiet --user -r (Join-Path $InstallDir 'requirements.txt')
    } catch {
        Write-Host "   ! pip install failed -- install manually: pip install -r $InstallDir\requirements.txt"
    }
}

Write-Host "`nInstalled."
Write-Host "`nTry it in Claude Code:"
Write-Host "    /dopaminemaxxing"
Write-Host "    /neurotarget"
Write-Host "`nOr run the CLI directly:"
Write-Host "    python $InstallDir\neurotarget.py recommend dopaminemaxxing"
Write-Host "    python $InstallDir\neurotarget.py fix .\styles.css dopaminemaxxing --colors"
