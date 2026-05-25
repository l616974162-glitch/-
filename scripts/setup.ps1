param(
    [switch]$WithOcr
)

$ErrorActionPreference = "Stop"

Write-Host "== Screen AI Translator setup =="

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
}

$Python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    throw "Virtual environment Python not found at $Python"
}

Write-Host "Upgrading pip..."
& $Python -m pip install -U pip

Write-Host "Installing lightweight runtime..."
& $Python -m pip install -e ".[ui,translate]"

if ($WithOcr) {
    Write-Host "Installing OCR dependencies. This may take several minutes..."
    & $Python -m pip install -e ".[ocr]"
} else {
    Write-Host "Skipping OCR dependencies. Run .\scripts\setup.ps1 -WithOcr when you are ready."
}

if (-not (Test-Path ".env") -and (Test-Path ".env.example")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example"
}

Write-Host "Running health check..."
& $Python -m screen_translator doctor
