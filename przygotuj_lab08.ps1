# Uruchom w katalogu sklonowanego repozytorium lub w folderze projektu.
# Dziala na Windows PowerShell 5.1 + Docker Desktop.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

if (Test-Path '.\tests\test_ci_fail.py') {
    Write-Host '[INFO] Usuwam celowo niepoprawny test z laboratorium 6.'
    Remove-Item '.\tests\test_ci_fail.py'
}

docker build -t lab05-ium-train:1.0 -f Dockerfile .
if ($LASTEXITCODE -ne 0) { throw 'Blad budowania obrazu bazowego.' }
docker build -t lab08-ium-ml:1.0 -f Dockerfile.jenkins .
if ($LASTEXITCODE -ne 0) { throw 'Blad budowania obrazu CI.' }

# Ruff automatycznie formatuje projekt przed sprawdzeniem.
# Wczesniejsze bledy EXE002, RUF059 i BLE001 poprawiono juz w tej paczce.
docker run --rm -v "${PWD}:/workspace" -w /workspace lab08-ium-ml:1.0 sh -c 'uv run --no-project ruff format . && uv run --no-project ruff check --fix . && uv run --no-project ruff format --check . && uv run --no-project ruff check . && uv run --no-project python -m pytest -q'
if ($LASTEXITCODE -ne 0) { throw 'Bledy Ruff lub testow. Skopiuj koncowe komunikaty.' }

Write-Host '[OK] Laboratorium 8 przygotowane. Jesli pracujesz w klonie Git, wykonaj git status.' -ForegroundColor Green

