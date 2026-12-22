# Instrukcje dla GitHub Copilot

# Demo Terraform na Azure (szkolenie)

Pracujesz w ograniczonej demo. Masz uprawnienia Contributor **tylko** na jednej,
już istniejącej grupie zasobów. Poświadczenia i nazwa RG są w zmiennych środowiskowych
(`ARM_*`, `TF_VAR_resource_group_name`, `TF_VAR_location`), więc nigdy ich nie wypisuj i nie
zapisuj do plików.

Zasady dotyczące samego kodu HCL (RG jako `data`, region, tagi, sufiksy nazw) są w
`.github/instructions/terraform.instructions.md` i ładują się przy pracy z plikami `.tf`.

## Ograniczenia demo

- Nie zmieniaj `resource_provider_registrations = "none"` w `providers.tf`. Providery są zarejestrowane
  przez prowadzącego, a Twoja tożsamość nie ma do tego uprawnień.
- Dozwolone rozmiary VM: tylko `Standard_B1s` (1 vCPU). Limit vCPU na region dla całej subskrypcji to 10,
  więc **maksymalnie 1 VM na kursanta jednocześnie** — usuń poprzednią VM (`terraform destroy`), zanim stawiasz kolejną.
- Zakazane (polityka Azure zablokuje): Azure Firewall, Bastion, VPN/ExpressRoute Gateway, Application Gateway,
  NAT Gateway, AKS, Databricks, Synapse, Cosmos DB, Cognitive Services, Front Door/CDN. Uwaga: `plan` dla nich
  przechodzi, a odrzuca je dopiero `apply`. Inne regiony niż `var.location` też blokuje polityka.
- Nie próbuj obchodzić uprawnień ani polityk. Przy `AuthorizationFailed` albo `RequestDisallowedByPolicy`
  zaproponuj tańsze lub mniejsze rozwiązanie albo powiedz użytkownikowi, że to blokada demo.
  `QuotaExceeded` zwykle oznacza, że VM już stoi (najpierw `destroy`). `AADSTS7000215` to wygasły sekret
  (ważny 7 dni), a nowy plik `.env` wydaje prowadzący.
- Nie czytaj `~/.tf-training/` i nie uruchamiaj `az login/role/policy/provider/lock`, `printenv`/`env`
  ani `terraform state rm/push`, `terraform force-unlock`. Hook to blokuje, więc nie próbuj tego obchodzić.

## Sposób pracy

1. Zmień kod (`main.tf`, `variables.tf`, `outputs.tf`). Po każdej edycji hook uruchamia `fmt` i `validate`.
2. `terraform plan` (albo `/plan-review`, żeby dostać recenzję planu).
3. Pokaż użytkownikowi krótkie podsumowanie planu i poproś o zgodę.
4. `terraform apply` **bez** `-auto-approve`. Użytkownik zatwierdza go sam.
5. Zweryfikuj wynik (`terraform output`, `az resource list -g $TF_VAR_resource_group_name -o table`).

Odpowiadaj po polsku, zwięźle.

## Komendy

```bash
source ~/.tf-training/studentNN.env   # w każdej nowej sesji terminala (nie czytaj tego pliku)
terraform init
terraform fmt -check -recursive -diff && terraform validate   # to samo robi CI (tam: init -backend=false)
terraform plan
./scripts/login.sh                    # opcjonalnie: az login jako service principal (do `az resource list`)
python3 scripts/check.py              # ruff + terraform fmt/validate (--fix naprawia formatowanie)
```

Testów nie ma. Weryfikacją jest `fmt` + `validate` + `plan`.

## Architektura

- Płaski root module, bez podmodułów i bez zdalnego backendu (stan lokalny). Zasoby są podzielone na pliki
  tematyczne: `network.tf`, `security.tf` (`random_string.suffix`), `monitoring.tf` (action group; alert
  na usunięcie RG to zadanie dla kursantów), `main.tf` (`data` RG + output). Zmienne są w `variables.tf`, a `alert_email` w `monitoring.tf`.
- Pliki `*.disabled` (`vm.tf.disabled`, `storage.tf.disabled`) to gotowe, wyłączone przykłady ćwiczeń
  (VM nginx `Standard_B1s`, storage account). Terraform je ignoruje. Włączasz je przez usunięcie
  rozszerzenia `.disabled`. Pamiętaj o limicie 1 VM. `vm.tf` czyta klucz `~/.ssh/id_ed25519.pub` (musi istnieć)
  i ma własny VNet/NSG (port 80 otwarty). `storage.tf` bierze sufiks z `md5` ID grupy zasobów, a nie z `random_string`.
- Alert activity log (zadanie kursantów) ma `location = "global"`, więc jest jedynym wyjątkiem od zasady `var.location`.

## Automatyzacja w `.github/`

- `instructions/terraform.instructions.md`: zasady HCL, ładowane automatycznie dla `*.tf` (`applyTo`).
- `hooks/terraform.json`: dwa hooki. `guard-terraform.sh` (`preToolUse`) blokuje `apply`/`destroy` z `-auto-approve`
  oraz komendy z listy zakazów powyżej (to odpowiednik `deny` z uprawnień). `tf-check.sh` (`postToolUse`)
  robi `fmt` + `validate` po edycji `.tf` (wymaga `jq` i wcześniejszego `terraform init`).
  Guard dopasowuje tekst całego wywołania, więc może dać fałszywy alarm, gdy takie słowa są w treści heredoca.
- `skills/plan-review/SKILL.md`: `/plan-review` uruchamia `terraform plan` i przekazuje wynik subagentowi
  `tf-reviewer` (`.github/agents/tf-reviewer.agent.md` w głównym repo, tylko odczyt).
- Pozwolenia na komendy terminala (`chat.tools.terminal.autoApprove`) są w ustawieniach VS Code
  (`.devcontainer/devcontainer.json`), a nie w repo-hookach. `apply`/`destroy` zawsze wymagają zgody.
- CI: `workflows/ci.yaml` (fmt + validate oraz job `trivy config` dla HIGH/CRITICAL, na razie tylko raportujący,
  na PR/push do `main`). `workflows/cd.yaml` uruchamiany ręcznie (plan, potem apply za zatwierdzeniem w środowisku `production`).
- `INSTRUKCJE-COPILOT.md` to instrukcja dla kursanta (setup, zasady, typowe błędy). Przy zmianie zasad demo aktualizuj
  ją razem z tym plikiem, z `instructions/terraform.instructions.md` i z `.github/agents/tf-reviewer.agent.md` (główne repo)
  (ten dopuszcza więcej rozmiarów VM niż `Standard_B1s` i nie wymienia Front Door/CDN).

## Conventional Commits

Pracujesz w [Conventional Commits](https://www.conventionalcommits.org/). Każdy commit i tytuł PR ma format
`<typ>(<zakres>): <opis>`, np. `feat(azure-deploy): dodaj alert na usunięcie RG`.

- Typy: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci`, `chore`.
- Zakres jest opcjonalny.
- Zmianę łamiącą zgodność oznacz `!` po typie lub zakresie albo stopką `BREAKING CHANGE:`.
