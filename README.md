# IUM - Laboratorium 6: GitHub Actions (CI)

![CI](https://github.com/Foxxiiak/lab05_ium/actions/workflows/ci.yml/badge.svg)

Projekt jest kontynuacja **laboratorium 5** (Wine, scikit-learn, Docker, dwa kontenery).
Dodano automatyczny pipeline CI: budowa i publikacja obrazu, testy, trening, ewaluacja, cache, sekret i artefakt.

## Jak to dziala

1. **prepare-image** buduje obraz z Dockerfile z lab. 5 i podczas push publikuje go do GHCR pod adresem `ghcr.io/foxxiiak/lab05-ium-trainer:main`.
2. **test-train** uruchamia job w tym obrazie Dockera (nie w lokalnym Docker Desktop).
3. Kolejne kroki: checkout → cache pip → zaleznosci → pytest → sekret → trening → ewaluacja → artefakt.
4. Gdy pytest zwroci blad, trening i zapis artefaktu **nie** beda wykonane (fail fast).

> Wazne: `container.image` wymaga obrazu dostepnego w rejestrze. Dlatego obraz powstaje w poprzedzajacym jobie. Podczas pull request z forka wykorzystywany jest ostatni obraz z galezi main (fork nie publikuje pakietu).

## Zanim wykonasz pierwszy push

- Zaloguj sie na GitHub konto **Foxxiiak** (jesli inne: zmien `foxxiiak` w `.github/workflows/ci.yml` i w adresie badge).
- Uzyj repozytorium **lab05_ium** z laboratorium 5 (jesli nie istnieje, zaloz puste repozytorium o tej nazwie, z galezia `main`).
- Repozytorium: **Settings → Secrets and variables → Actions → New repository secret**.
  - Name: `API_KEY`
  - Secret: dowolny testowy ciag, np. `lab06-demo-key` (nie wpisuj go w kodzie ani na screenie).
- Domyslny `GITHUB_TOKEN` udostepnia GitHub; nie musisz go tworzyc recznie.
- Workflow ma `permissions: packages: write`, aby publikowac obraz do GHCR.

## Wrzucenie projektu na GitHub (PowerShell)

Otworz PowerShell w katalogu `lab06_IUM_projekt` (kopii plikow laboratorium 5 z dodanym workflow). Jesli masz juz lokalne repo lab05 z `.git`, przekopiuj do niego z ZIP nowy plik `.github/workflows/ci.yml`, poprawiony Dockerfile i README, a nastepnie po prostu wykonaj `git add .`, `git commit` i `git push`. Jesli repozytorium lokalnego jeszcze nie ma:

```powershell
git init -b main
git add .
git status --short
git commit -m "Laboratorium 6 - konfiguracja GitHub Actions"
git remote add origin https://github.com/Foxxiiak/lab05_ium.git
git push -u origin main
```

**Nie** dodawaj pliku `.env` ani prawdziwych sekretow.

## Co sfotografowac do sprawozdania

1. **Actions → IUM Lab 6 - CI**: zielony przebieg oraz lista krokow w `Testy i trening w obrazie ML`.
2. **Actions → przebieg → Artifacts**: plik `wine-model`.
3. **Settings → Secrets and variables → Actions**: widoczna **tylko nazwa** `API_KEY`, bez wartosci.
4. **Czerwony przebieg**: dodaj ponizszy test i zrob push, potem zrzut kroku `Testy pytest (fail fast)` i niewykonanych pozniejszych krokow.
5. **README.md na GitHub**: dzialajaca odznaka statusu CI po przywroceniu zielonego przebiegu.

## Kontrolowany blad testu (zadanie 4)

Na koncu `tests/test_data_prep.py` dopisz na chwile:

```python
def test_celowo_nieprawidlowy():
    assert 1 == 2
```

Wykonaj:

```powershell
git add tests/test_data_prep.py
git commit -m "Celowy błąd testu - demonstracja fail fast"
git push
```

Gdy GitHub zakonczy przebieg na czerwono, wykonaj screen. Aby przywrocic poprzednia wersje bez edytowania testu recznie:

```powershell
git revert HEAD --no-edit
git push
```

Ostatni przebieg znowu powinien byc zielony. Zrob screen badge w README.

## Lokalny test (opcjonalnie)

```powershell
py -m pip install -r requirements.txt
$env:TARGET_COLUMN="target"
py -m pytest -v
```

## Konfiguracja vs sekrety

Zwykle zmienne konfiguracyjne: `DATA_PATH`, `TARGET_COLUMN`, `TEST_SIZE`, `RANDOM_SEED`,
`MODEL_TYPE`, `MODEL_PATH`, `RESULTS_PATH`, `MAX_ITER`, `REGULARIZATION_C`,
`SOLVER`, `STATUS_PORT`. W panelu HTTP lab. 5 dodatkowo: `TRAIN_STATUS_URL`,
`PORT`, `PYTHONUNBUFFERED` i sciezka do wynikow. Nie wymagaja poufnosci.

**Sekret:** `API_KEY` (przykladowy demonstracyjny), przechowywany w GitHub Secrets.
Nie wolno go umieszczac jawnie w repozytorium.

## Dlaczego cache, a dlaczego artefakt?

Cache przyspiesza kolejne uruchomienia i moze byc odtwarzany. Model i wynik to rezultat konkretnego przebiegu,
wiec trafia do `actions/upload-artifact`. Obraz Dockera ma juz zaleznosci ML,
dlatego sam cache pip moze w tym wariancie dac niewielki zysk czasowy.

## Uwaga na pull request

Pierwszy push na `main` musi opublikowac obraz GHCR. Dla PR po pierwszym push uzywany jest juz dostepny obraz.
Sekrety z repozytorium nie sa zwykle przekazywane do PR z niezaufanych forkow, wiec demonstracyjny test sekretu moze tam byc niedostepny.
