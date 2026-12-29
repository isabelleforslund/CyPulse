# PR-rutin för CyPulse

Syfte: alla ändringar som ska in i `main` går via en Pull Request. Ingen direktpush till `main`.

## Regler

- `main` är skyddad: **PR krävs** och **minst 1 approval** krävs innan merge.
- Ruleset `peer-rewiev-rules` (aktivt på `main`) kräver även **signerade commits** och godkända säkerhetskontroller. Notis: ruleset har en bypass-actor för `isabelleforslund` (läge `pull_request`) – trots det ska direktpush till `main` undvikas; alla ändringar går via PR.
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

4. Committa (signerat; signering krävs av ruleset, och lokalt kan `commit.gpgsign=true` vara satt):
   ```bash
   git add <filer>
   git commit -S -m "kort beskrivning"
   ```
5. Pusha branchen:
   ```bash
   git push -u origin feature/<kort-namn>
   ```

6. Öppna PR på GitHub:
   - **base:** `main`
   - **compare:** din feature-branch
   - Använd `.github/pull_request_template.md` (syfte, ändringar, skills, verifiering, AI-användning).
   - Länka issue med `Closes #<nummer>`.
   - Kör `@pr-verification` (alla PR:er) och `@security-review` vid ändringar i config, nätverk, filskrivning eller extern feed-data (se `skills/` och `AGENTS.md`).
   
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
- Andra testet: direktpush ska nu avvisas av regeln. Notis: resultatet dokumenterades inte i den här filen efter testet; kontrollera aktuellt beteende mot aktiva ruleset-inställningar (bypass-actor finns för ägaren).
