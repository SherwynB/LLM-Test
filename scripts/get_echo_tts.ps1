[CmdletBinding()]
param(
    [switch]$InstallRequirements
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Destination = Join-Path $ProjectRoot "models\echo_tts"
$Python = Join-Path $ProjectRoot "venv\Scripts\python.exe"

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git is required to fetch Echo-TTS. Install Git, then run this script again."
}

if (Test-Path -LiteralPath $Destination) {
    throw "Echo-TTS already exists at $Destination. Remove or update it deliberately; this script will not overwrite it."
}

& git clone --depth 1 https://github.com/jordandare/echo-tts.git $Destination

if ($InstallRequirements) {
    if (-not (Test-Path -LiteralPath $Python)) {
        throw "Create Aurora's venv first with .\bootstrap.ps1."
    }
    & $Python -m pip install -r (Join-Path $Destination "requirements.txt")
}

Write-Host "Echo-TTS source is ready at $Destination. Model weights download on first Echo-TTS run unless a local Hugging Face cache is configured."
