# AGENTS.md

Odpowiadaj po polsku i zwięźle.

## Zakres repozytorium

- Repo ma dwa niezależne obszary. `api/` to FastAPI + SQLite, a `azure-deploy/` to
  osobny root module Terraform. Nie rozszerzaj zmian na drugi obszar bez wyraźnej potrzeby.
- Polecenia uruchamiaj z katalogu danego obszaru; konfiguracje i ścieżki są względem niego.
- Szczegółowe ograniczenia są w `api/CLAUDE.md` i `azure-deploy/CLAUDE.md`. Przy zmianie
  zasad synchronizuj też odpowiadające instrukcje i agenty w `.github/` oraz `.claude/`.

## API (`api/`)

- Zależności zarządza `uv`; nie używaj `pip` ani `uv pip`, nie edytuj `uv.lock` ręcznie.
- Instalacja zgodna z CI: `uv sync --locked`.
- Pełna weryfikacja zgodna z CI: `uv run --no-sync python check.py` (Ruff lint,
  `ruff format --check`, pytest z wymaganym pokryciem gałęzi >= 90%).
- Test skupiony: `uv run pytest tests/test_main.py::test_create_and_redirect`; plik:
  `uv run pytest tests/test_main.py`.
- Układ jest płaski (`package = false`): `main.py` zawiera aplikację i endpointy,
  `config.py` ustawienia, a `db.py` połączenia i schemat.
- Ustawienia czytaj wyłącznie przez `config.Settings` (`SHORT_URL_*`, opcjonalnie `.env`).
  `get_settings()` jest cache'owane; test zmieniający env musi wywołać
  `get_settings.cache_clear()`. Nie czytaj ani nie wypisuj `.env`.
- Korzystaj z `get_db`; SQL musi być parametryzowany, a wiersze mają typ `sqlite3.Row`.
  Licznik przekierowań jest zwiększany atomowo przez `UPDATE ... RETURNING`.
- `TestClient` używaj jako context managera, bo dopiero lifespan inicjalizuje tabelę.
  Migracji nie ma: `CREATE TABLE IF NOT EXISTS` nie aktualizuje istniejącej bazy.
- Kody skrótów generuje `secrets` (małe litery i cyfry), z retry do
  `MAX_CODE_ATTEMPTS`; po wyczerpaniu prób odpowiedź ma status 503.
- Nie zostawiaj uruchomionego `uvicorn`; endpointy weryfikuj przez testy.
- Pełny stack API + Loki + Alloy + Grafana uruchamia się z root repo:
  `docker compose up -d --build`.

## Azure (`azure-deploy/`)

- Poświadczenia i parametry są w `ARM_*`, `TF_VAR_resource_group_name` i
  `TF_VAR_location`. Nie wypisuj ich i nie czytaj plików `~/.tf-training/*`.
- Kolejność weryfikacji: `terraform init`, następnie
  `terraform fmt -check -recursive -diff`, `terraform validate`, `terraform plan`.
  Testów nie ma. `python3 scripts/check.py` uruchamia `validate` tylko, gdy istnieje
  `.terraform/`, i pomija brakujące narzędzia, więc nie zastępuje pełnej weryfikacji.
- Grupa zasobów już istnieje: zachowaj ją jako
  `data.azurerm_resource_group.main`; zasoby umieszczaj w niej, używaj
  `var.location` i dziedzicz jej tagi. Jedyny celowy wyjątek lokalizacji to alert
  activity log z `location = "global"`.
- Nie zmieniaj `resource_provider_registrations = "none"` w `providers.tf`.
- Demo dopuszcza tylko jedną VM `Standard_B1s` na kursanta. Pliki `*.disabled` są
  nieaktywnymi ćwiczeniami; Terraform zacznie je czytać dopiero po zmianie rozszerzenia.
- Polityka demo blokuje m.in. Firewall, Bastion, gatewaye, NAT Gateway, AKS,
  Databricks, Synapse, Cosmos DB, Cognitive Services i Front Door/CDN; `plan` może
  tego nie wykryć. Nie obchodź błędów uprawnień ani polityk.
- Nazwy globalne wymagają unikalnego sufiksu. Stan jest lokalny (brak zdalnego
  backendu), a workflow CD zapisuje go po `apply`.
- `terraform apply` i `terraform destroy` wymagają uprzedniej zgody użytkownika;
  nigdy nie dodawaj `-auto-approve`.
