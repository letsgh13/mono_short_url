# AGENTS.md

Odpowiadaj po polsku i zwięźle.

## Granice repozytorium

- `api/` i `azure-deploy/` są niezależne; nie zmieniaj obu bez wyraźnej potrzeby.
- Przed zmianą przeczytaj odpowiednio `api/CLAUDE.md` albo `azure-deploy/CLAUDE.md`; zawierają
  ograniczenia bezpieczeństwa i konwencje danej części.
- `api/` ma płaski układ bez pakietu: `main.py` to aplikacja FastAPI, `config.py` ustawienia,
  a `db.py` obsługa SQLite. `azure-deploy/` jest jednym płaskim root module Terraforma.

## API

Uruchamiaj z `api/`:

```bash
uv sync
uv run python check.py
uv run pytest tests/test_main.py::test_create_and_redirect --no-cov
uv run ruff format . && uv run ruff check --fix .
```

- `check.py` jest pełną kontrolą CI: Ruff lint, format check, pytest i co najmniej 90% branch coverage.
  Przy testach skupionych używaj `--no-cov`, inaczej próg dotyczy całego projektu.
- Zależności dodawaj przez `uv add` (`--dev` dla deweloperskich); nie edytuj `uv.lock` ręcznie.
- Nie czytaj `api/.env`; ustawienia mają prefiks `SHORT_URL_`. `get_settings()` jest cache'owane,
  więc testy zmieniające środowisko muszą wywołać `get_settings.cache_clear()`.
- `TestClient` otwieraj w `with`: dopiero lifespan tworzy tabelę. Migracji nie ma, a
  `CREATE TABLE IF NOT EXISTS` nie aktualizuje istniejącego schematu.
- `api/Dockerfile` kopiuje moduły jawnie. Każdy nowy moduł aplikacji dopisz do instrukcji `COPY`.
- Monitoring parsuje standardowe logi Uvicorna. Zmiana formatu lub `--no-use-colors` wymaga zmian
  w `api/monitoring/config.alloy` i dashboardzie Grafany. Healthcheck `/openapi.json` jest celowo
  odfiltrowany z logów.
- Nazwa projektu Compose `short-url` musi pozostać zgodna w obu plikach Compose i filtrze Alloy.
  Pełny stos uruchamia się z korzenia przez `docker compose up -d --build`.

## Terraform / Azure

Uruchamiaj z `azure-deploy/` po `source ~/.tf-training/studentNN.env`; nie czytaj ani nie wypisuj
tego pliku lub zmiennych poświadczeń.

```bash
terraform init
terraform fmt -check -recursive -diff && terraform validate
terraform plan
python3 scripts/check.py
```

- Testów nie ma; weryfikacja to `fmt`, `validate` i, gdy są poświadczenia, `plan`.
  `scripts/check.py` pomija `validate`, dopóki nie istnieje `.terraform/`.
- Grupa zasobów już istnieje: zachowaj `data.azurerm_resource_group.main`, `var.location`,
  odziedziczone tagi i `resource_provider_registrations = "none"`.
- Demo dopuszcza tylko jedną VM `Standard_B1s` na kursanta. Pliki `*.disabled` są celowo
  nieaktywne; Terraform zacznie je czytać dopiero po usunięciu rozszerzenia.
- `terraform apply` i `terraform destroy` wymagają wyraźnej zgody użytkownika i nigdy
  `-auto-approve`. Nie obchodź błędów uprawnień ani polityk Azure.
- Stan jest celowo wersjonowany, a ręczny workflow CD po zatwierdzeniu commituje
  `azure-deploy/terraform.tfstate`; nie edytuj go ręcznie.
- CI ma domyślny `working-directory: azure-deploy`; każdy nowy job spoza Terraforma musi go
  nadpisać. Skan Trivy obecnie tylko raportuje (`exit-code: "0"`).

## Współzależne konfiguracje

- Wersje `uv` i Pythona są zsynchronizowane między `api/Dockerfile`, CI i devcontainerem.
- Zmiany zasad lub automatyzacji Claude aktualizuj również w odpowiadających plikach
  `.github/` dla Copilota; mapę odpowiedników zawiera rootowy `CLAUDE.md`.
