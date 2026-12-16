# PR-rutin för CyPulse

Syfte: alla ändringar som ska in i `main` går via en Pull Request. Ingen direktpush till `main`.

## Regler

- `main` är skyddad: **PR krävs** och **minst 1 approval** krävs innan merge.
- Regeln ska gälla även ägaren (`Do not allow bypassing the above settings` / `Include administrators`).
- Även om du har write-access ska du inte pusha direkt till `main`.
- Kollegan läggs till som collaborator (det ger write-access i ett personligt repo) och granskar PR:ar.

## Arbetsflöde

1. Utgå från uppdaterad `main`:
   ```bash
   git switch main
   git pull
   ```
2. Skapa en branch:
   ```bash
   git switch -c feature/<kort-namn>
   ```
   Exempel: `docs/pr-rutin`, `fix/article-output`.
3. Gör ändringen och kör kontrollerna:
   ```bash
   .venv/bin/python -m pytest -q
   .venv/bin/ruff check .
   .venv/bin/python -m cypulse
   ```
4. Committa (signerat):
   ```bash
   git add <filer>
   git commit -m "kort beskrivning"
   ```
5. Pusha branchen:
   ```bash
   git push -u origin feature/<kort-namn>
   ```
6. Öppna PR på GitHub:
   - **base:** `main`
   - **compare:** din feature-branch
   - Fyll i syfte, ändringar, tester och hur AI-agenten användes.
   - Länka issue med `Closes #<nummer>`.
7. Klicka **Request reviewers** och välj kollegan.
8. Vänta på **Approve**. Merge först efter godkännande (`Squash and merge` fungerar).
9. Ta bort branchen efter merge.

## Om approvalen försvinner

Om `Dismiss stale approvals when new commits are pushed` är aktiverad och du pushar nya commits efter godkännandet, måste kollegan granska igen.

## Test av inställningarna

Det här dokumentet är commitat lokalt på `main` just för att testa skyddet:

```bash
git push origin main
```

**Förväntat:** GitHub avvisar pushen med ett meddelande om skyddad branch / krav på pull request.

Om pushen lyckas är regeln inte aktiv för `main`. Kontrollera då:

- `Settings → Branches` eller `Rulesets`
- att `main` har krav på PR + 1 approval
- att `Do not allow bypassing the above settings` är kryssat

Efter en avvisad push kan du fortsätta via PR:

```bash
git switch -c docs/pr-rutin
git push -u origin docs/pr-rutin
```

Öppna sen PR mot `main` och be om review.

## Verifieringslogg

- Första testet (09:36): direktpush till `main` gick igenom. Orsak: ruleset `peer-rewiev-rules` hade `enforcement: disabled`.
- Åtgärd (09:39): Enforcement status ändrades till **Active**.
- Andra testet: direktpush ska nu avvisas av regeln. Resultatet förs in här efter testet.
