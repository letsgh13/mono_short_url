---
name: triage
description: Analiza logów usługi Compose z ostatnich 30 minut i przyczyna
argument-hint: [usluga]
---

Przeanalizuj logi usługi podanej w argumencie (bez argumentu: wszystkich usług). System opisany w `.github/copilot-instructions.md`.

## Stan i logi

Uruchom w terminalu, zastępując `<usluga>` argumentem:

1. `docker compose ps`
2. `docker compose logs --since 30m <usluga> 2>&1 | grep -v INFO | tail -n 500`

Wskaż pierwszą linię problemu (cytat), przyczynę i 3 polecenia do odczytu.
