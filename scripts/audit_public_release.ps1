[CmdletBinding()]
param(
    [switch]$RequireStagedFiles
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $ProjectRoot

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git is required for this audit."
}

& git rev-parse --is-inside-work-tree *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Run 'git init' in the project folder before using this audit."
}

$PrivatePaths = @(
    ".env",
    "data/profiles/profile.json",
    "reference/EN.wav",
    "models/echo-tts-cache",
    "venv/pyvenv.cfg"
)

$Failures = [System.Collections.Generic.List[string]]::new()
foreach ($Path in $PrivatePaths) {
    & git check-ignore -q -- $Path
    if ($LASTEXITCODE -ne 0) {
        $Failures.Add("Expected Git to ignore: $Path")
    }
}

$CandidateFiles = & git ls-files -co --exclude-standard
$TextExtensions = @(".md", ".py", ".ps1", ".toml", ".txt", ".yaml", ".yml", ".json", ".in")
$MachinePathPattern = '([A-Za-z]:\\Users\\|/Users/|OneDrive|Desktop[\\/]|Documents[\\/])'

foreach ($File in $CandidateFiles) {
    if ($File -eq "scripts/audit_public_release.ps1") {
        continue
    }
    if (-not (Test-Path -LiteralPath $File)) {
        continue
    }
    if ([System.IO.Path]::GetExtension($File).ToLowerInvariant() -notin $TextExtensions) {
        continue
    }
    $Matches = Select-String -LiteralPath $File -Pattern $MachinePathPattern
    foreach ($Match in $Matches) {
        $Failures.Add("Possible machine-specific path: ${File}:$($Match.LineNumber)")
    }
}

$StagedFiles = & git diff --cached --name-only
if ($RequireStagedFiles -and -not $StagedFiles) {
    $Failures.Add("No files are staged. Run 'git add .' and audit again.")
}

$PublicTemplates = @(
    ".env.example",
    "data/README.md",
    "reference/README.md",
    "models/README.md"
)

foreach ($File in $StagedFiles) {
    $IsLocalEnvironmentFile = $File -match '(^|/)\.env($|\.)'
    $IsPrivateDirectory = $File -match '(^|/)(data|reference|models|venv|\.venv)/'
    if ((($IsLocalEnvironmentFile -or $IsPrivateDirectory) -and $File -notin $PublicTemplates) -or
        $File -match '\.(wav|mp3|flac|ogg|m4a|vrm|vroid|blend|fbx)$') {
        $Failures.Add("Private or generated file is staged: $File")
    }
}

if ($Failures.Count) {
    Write-Host "Public-release audit failed:" -ForegroundColor Red
    $Failures | ForEach-Object { Write-Host " - $_" -ForegroundColor Red }
    exit 1
}

Write-Host "Public-release audit passed. Review the staged file list and Git author identity before committing." -ForegroundColor Green
