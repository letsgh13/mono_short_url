---
name: commit-msg
description: Proponuje komunikat commita w stylu Conventional Commits na podstawie staged changes. Nie wykonuje commita.
disable-model-invocation: true
allowed-tools: Bash(git diff *)
---

# Komunikat commita (Conventional Commits)

Zaproponuj komunikat commita dla zmian dodanych do indeksu. **Nie wykonuj `git commit`**, nie dodawaj i nie usuwaj plików z indeksu.

## Kroki

1. Pobierz zmiany w indeksie poleceniem `git diff --staged` (opcjonalnie `--stat` na początku, żeby zobaczyć listę plików).
2. Jeśli indeks jest pusty, powiedz to wprost i zakończ. Nie zgaduj komunikatu na podstawie niestaged zmian.
3. Ustal typ zmiany:
   - `feat` nowa funkcjonalność (np. nowy endpoint),
   - `fix` poprawka błędu,
   - `test` zmiany tylko w testach,
   - `docs` tylko dokumentacja,
   - `refactor` zmiana struktury bez zmiany zachowania,
   - `ci` workflow w `.github/`,
   - `chore` pozostałe (np. zależności, pliki konfiguracyjne).
4. Ustal zakres (`scope`) z nazwy katalogu: `api`, `azure-deploy`, `ci`, `claude` itp. Pomiń, jeśli zmiana obejmuje wiele obszarów bez wspólnego zakresu.
5. Napisz opis w trybie rozkazującym, angielskim, małymi literami, bez kropki na końcu, do około 72 znaków w pierwszej linii.
6. Jeśli zmiana wymaga wyjaśnienia (np. zmiana zachowania API albo ryzyko), dodaj treść po pustej linii. Zawijaj ją do 72 znaków.

## Format wyjścia

Pokaż komunikat w bloku kodu, a pod nim krótko: jakie pliki weszły w zakres i dlaczego wybrano dany typ i zakres.

## Weryfikacja

Przed podaniem komunikatu sprawdź:
- pierwsza linia ma postać `typ(zakres): opis` albo `typ: opis`,
- typ jest jednym z dozwolonych powyżej,
- opis nie zaczyna się od wielkiej litery i nie kończy kropką,
- pierwsza linia ma najwyżej 72 znaki,
- jest pusta linia między nagłówkiem a treścią (jeśli treść istnieje),
- komunikat opisuje to, co widać w diffie, a nie to, co zamierzono.

Jeśli którykolwiek punkt nie jest spełniony, popraw komunikat i sprawdź ponownie. Na końcu napisz, że weryfikacja przeszła, albo wypisz, co nie przeszło.
