param(
    [ValidateSet("3.11", "3.12")]
    [string]$PythonVersion = "3.11"
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    throw "Python Launcher (py.exe) was not found. Install Python $PythonVersion first."
}

& py "-$PythonVersion" -m venv venv
& .\venv\Scripts\python.exe -m pip install --upgrade pip
& .\venv\Scripts\python.exe -m pip install -e .

Write-Host "Environment ready. Provision Ollama, Whisper, and optional Echo-TTS assets, then run:"
Write-Host ".\venv\Scripts\python.exe main.py"
