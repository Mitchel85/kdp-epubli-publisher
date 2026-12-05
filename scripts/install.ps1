<#
.SYNOPSIS
    Installiert oder aktualisiert das Antigravity-Plugin "kdp-epubli-publisher" unter Windows.
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\install.ps1
#>
[CmdletBinding()]
param(
    [string]$RepoUrl = "https://github.com/Mitchel85/kdp-epubli-publisher.git",
    [string]$TargetDir = (Join-Path $env:USERPROFILE ".gemini\config\plugins\kdp-epubli-publisher")
)

$ErrorActionPreference = "Stop"

Write-Host "=== KDP & epubli Self-Publishing Suite — Antigravity Installer ===" -ForegroundColor Cyan

$pluginsRoot = Split-Path -Parent $TargetDir
if (-not (Test-Path $pluginsRoot)) {
    New-Item -ItemType Directory -Path $pluginsRoot -Force | Out-Null
}

$scriptRepoRoot = Split-Path -Parent $PSScriptRoot
$runningFromLocalClone = (Test-Path (Join-Path $scriptRepoRoot "plugin.json")) -and ((Resolve-Path $scriptRepoRoot).Path -ne (Resolve-Path $TargetDir -ErrorAction SilentlyContinue))

if (Test-Path (Join-Path $TargetDir ".git")) {
    Write-Host "Plugin bereits vorhanden — aktualisiere via git pull..." -ForegroundColor Yellow
    git -C $TargetDir pull --ff-only
} elseif (Test-Path $TargetDir) {
    Write-Host "Hinweis: Zielordner existiert bereits ohne .git ($TargetDir)." -ForegroundColor Yellow
    Write-Host "Bitte Ordner sichern/entfernen oder manuell aktualisieren." -ForegroundColor Yellow
    exit 1
} elseif (Get-Command git -ErrorAction SilentlyContinue) {
    Write-Host "Klone Repository nach $TargetDir ..." -ForegroundColor Green
    git clone $RepoUrl $TargetDir
} elseif ($runningFromLocalClone) {
    Write-Host "Git nicht gefunden — kopiere lokalen Ordner nach $TargetDir ..." -ForegroundColor Green
    Copy-Item -Path $scriptRepoRoot -Destination $TargetDir -Recurse -Force
} else {
    Write-Error "Weder 'git' noch lokale Plugin-Dateien gefunden. Bitte Git installieren oder ZIP manuell entpacken."
    exit 1
}

Write-Host "`n=== Integrations- & Systemcheck ===" -ForegroundColor Cyan
$required = @(
    "plugin.json",
    "rules\AGENTS.md",
    "skills\kdp-epubli-book-builder\SKILL.md",
    "skills\kdp-epubli-marketing\SKILL.md"
)
foreach ($rel in $required) {
    $full = Join-Path $TargetDir $rel
    if (Test-Path $full) {
        Write-Host "  [OK]   $rel" -ForegroundColor Green
    } else {
        Write-Host "  [FEHLT] $rel" -ForegroundColor Red
        exit 1
    }
}

$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    $pyVer = & python --version 2>&1
    Write-Host "  [OK]   $pyVer" -ForegroundColor Green
    & python -c "import pypdf" 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK]   Python-Paket 'pypdf' installiert" -ForegroundColor Green
    } else {
        Write-Host "  [INFO] Python-Paket 'pypdf' fehlt (für PDF-Preflight: pip install pypdf)" -ForegroundColor Yellow
    }
} else {
    Write-Host "  [INFO] Python 3.10+ nicht im PATH gefunden (für lokale Build-Skripte empfohlen)" -ForegroundColor Yellow
}

Write-Host "`nFertig! Plugin installiert unter:" -ForegroundColor Green
Write-Host "  $TargetDir"
Write-Host "Öffne jetzt ein neues Gespräch in Antigravity (unter Customizations -> Plugins sofort sichtbar)." -ForegroundColor Cyan
