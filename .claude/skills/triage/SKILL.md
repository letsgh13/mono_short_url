---
name: triage
description: Analiza logów usługi Compose z ostatnich 30 minut i przyczyna
argument-hint: [usluga]
allowed-tools: Bash(docker compose logs *) Bash(docker compose ps *)
---

Przeanalizuj logi usługi $ARGUMENTS. System opisany w CLAUDE.md.

## Stan i logi

!`docker compose ps`

!`docker compose logs --since 30m $ARGUMENTS 2>&1 | grep -v INFO | tail -n 500`

Wskaż pierwszą linię problemu (cytat), przyczynę i 3 polecenia do odczytu.
