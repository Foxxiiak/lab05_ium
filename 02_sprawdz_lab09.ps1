# Windows PowerShell 5.1; uruchom w katalogu repozytorium.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

docker build -t lab05-ium-train:1.0 -f Dockerfile .
if ($LASTEXITCODE -ne 0) { throw 'Nie udalo sie zbudowac obrazu bazowego.' }
docker build -t lab08-ium-ml:1.0 -f Dockerfile.jenkins .
if ($LASTEXITCODE -ne 0) { throw 'Nie udalo sie zbudowac obrazu CI.' }

$sharedArgs = @('--rm', '-v', "${PWD}:/workspace", '-w', '/workspace', '-e', 'TARGET_COLUMN=target', '-e', 'DATA_PATH=data/wine.csv', '-e', 'TEST_SIZE=0.2', '-e', 'RANDOM_SEED=42', '-e', 'REGULARIZATION_C=1.0', '-e', 'SOLVER=lbfgs', 'lab08-ium-ml:1.0')

# Ruff i testy; formatowanie tylko sprawdzamy - nie zmieniamy kodu bez wiedzy.
docker run @sharedArgs sh -c 'uv run --no-project ruff format --check . && uv run --no-project ruff check . && uv run --no-project python -m pytest -q'
if ($LASTEXITCODE -ne 0) { throw 'Bledy Ruff lub testow. Skopiuj log.' }

# Udany lokalny potok.
docker run @sharedArgs sh -c 'uv run --no-project python prepare_data.py && uv run --no-project python train_model.py --max-iter 1000 && uv run --no-project python evaluate_model.py --min-accuracy 0.90'
if ($LASTEXITCODE -ne 0) { throw 'Nie udalo sie przejsc progu 0.90.' }

# Celowo niemozliwy prog: wymagana jest porazka, wiec sprawdzamy kod 1.
docker run @sharedArgs sh -c 'uv run --no-project python evaluate_model.py --min-accuracy 1.01'
if ($LASTEXITCODE -eq 0) { throw 'BLAD: prog 1.01 powinien dac niepowodzenie.' }
Write-Host '[OK] Oczekiwana porazka progu 1.01 zostala wykryta.' -ForegroundColor Green

# Przywroc metrics.json z pozytywnej oceny.
docker run @sharedArgs sh -c 'uv run --no-project python evaluate_model.py --min-accuracy 0.90'
if ($LASTEXITCODE -ne 0) { throw 'Nie udalo sie przywrocic metryk sukcesu.' }
Write-Host '[OK] Testy i oba scenariusze Evaluate przebiegly prawidlowo.' -ForegroundColor Green
