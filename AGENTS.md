# AGENTS.md – CyPulse

## Syfte

CyPulse är ett litet Python-verktyg som läser RSS/Atom-flöden och sammanställer en överblickbar briefing. Den här filen beskriver hur AI-agenter och människor ska arbeta i repot.

## Läs först

- `README.md` – syfte, installation, körning och flaggor.
- `config/feeds.toml` – källor som verktyget läser.

## Arbetsregler

- Ta **en uppgift i taget** och koppla PR:en till sin issue med `Closes #...`.
- Håll diffen liten. Inga stora refaktoreringar eller nya features utanför planen.
- AI-agenten föreslår och implementerar; **Isabelle granskar och bestämmer** (human-in-the-loop).
- Innan PR: följ `@pr-verification` (alla PR:er) och `@security-review` (vid ändringar i config, nätverk, filskrivning eller extern feed-data) i `skills/`, och redovisa resultatet med `.github/pull_request_template.md` under `## Skills tillämpade` och `## Verifiering`.
- Dokumentation skrivs på svenska och kommentarer skrivs på engelska.
- Ändra inte issue-rubriker, labels, milestones eller GitHub-strukturen utan att Isabelle har sagt ja.

## Kodstandard

- Följ PEP 8 och `ruff`.
- Felaktig/saknad indata ska ge tydliga felmeddelanden och relevanta exit-koder – aldrig en okontrollerad krasch.
- Nya flaggor ska finnas i både `--help` och `README.md`.
- Undvik att duplicera logik; normalisera data på ett ställe.

## Guardrails

- Använd aldrig `shell=True`, `eval` eller `exec` på data från feed, config eller användaren.
- Validera feed-URL:er till `http`/`https`; verifiera TLS och använd rimlig timeout vid nätverksanrop.
- Förvara inga secrets i repot eller i loggar. API-nycklar läses från miljövariabler.
- Skriv rapportfiler bara under avsedd katalog, med säkert timestampat filnamn och kontrollerad felhantering.
- Lita aldrig på extern feed-data som "redan ren" – normalisera och begränsa utdata.

## Verifiering före PR

```bash
.venv/bin/python -m pytest -q
.venv/bin/ruff check .
.venv/bin/python -m cypulse
```

PR-beskrivningen ska ange: syfte, vad som ändrades, vilka tester/kontroller som kördes och om/hur AI använts.

## AI-attribution

GitHub-visningen kan inte särskilja agent eller människa skapade ett issue. AI-ursprung markeras därför på tre sätt:

1. Labelen `ai-generated` på issue/PR.
2. En standardrad överst i beskrivningen: `> Skapad av AI-agent (OpenCode) på begäran av Isabelle, <datum>.` (för PR:er: `> Ursprung: AI-agent (OpenCode) på begäran av Isabelle, <datum>. Granskad av Isabelle.`).
3. Tabellen nedan, som är den samlade bevisningen vid inlämning.

| Objekt | Repo | Datum | Ursprung |
|---|---|---|---|
| [#22 MVP: Funktionalitet](https://github.com/isabelleforslund/CyPulse/issues/22) | CyPulse | 2026-12-19 | AI-agent |
| [#23 Lägg till AGENTS.md](https://github.com/isabelleforslund/CyPulse/issues/23) | CyPulse | 2026-12-20 | AI-agent |
| [#24 Lägg till VISION.md](https://github.com/isabelleforslund/CyPulse/issues/24) | CyPulse | 2026-12-20 | AI-agent |
| [#25 MVP: Säkerhet](https://github.com/isabelleforslund/CyPulse/issues/25) | CyPulse | 2026-12-20 | AI-agent |
| [#26 MVP+: Funktionalitet](https://github.com/isabelleforslund/CyPulse/issues/26) | CyPulse | 2026-12-20 | AI-agent |
| [#27 Projekt: Krav VG-nivå](https://github.com/isabelleforslund/CyPulse/issues/27) | CyPulse | 2026-12-20 | AI-agent |
| [#12 Övning 1: G-nivå](https://github.com/isabelleforslund/as20-practice/issues/12) | as20-practice | 2026-12-20 | AI-agent |
| [#13 Övning 1: VG-nivå](https://github.com/isabelleforslund/as20-practice/issues/13) | as20-practice | 2026-12-20 | AI-agent |
| [#14 Övning 2: VG-nivå](https://github.com/isabelleforslund/as20-practice/issues/14) | as20-practice | 2026-12-20 | AI-agent |
| [#16 Övning 3: VG-nivå](https://github.com/isabelleforslund/as20-practice/issues/16) | as20-practice | 2026-12-20 | AI-agent |
| [#6 feat: show article fields in terminal output](https://github.com/isabelleforslund/CyPulse/pull/6) | CyPulse | 2026-12-16 | AI-agent, granskad av Isabelle |

Tidigare AI-skapade CyPulse #28 samt `as20-practice` #11 och #15 finns inte längre efter omstruktureringen 2026-12-21. De kvarvarande tio issuesen plus PR #6 är markerade.
