# Arbejde med Morgenavisen

Svar kort på dansk. Læs [projektet](PROJECT.md), [planen](ROADMAP.md) og [status](STATUS.md) før ændringer. Kontrollér den aktuelle gren og koden. Antag ikke adgang til tidligere chats.

Ved PARA-adgang læses ejerens Agent Operating Guide først, derefter projektstatus, Next Action og Udviklingslog. Bevar historik og råtekst. Aktivér ingen Notion AI-agenter. Hvis adgangen mangler, oplys hvad der ikke kunne kontrolleres eller logges.

## Arbejdsgang

- Skeln mellem forslag, aftaler og afprøvede funktioner. Hold arbejdet inden for den bestilte fase. Undgå ekstra driftsudgifter.
- Brug eksisterende testdata. Indsamlingsscripts kan overskrive data. Brug isolerede kopier til forsøg, og hold testudgaver adskilt fra den publicerede avis.
- Kør relevante tests. Python-suiten køres fra roden med `python -m unittest discover -s scripts -p 'test_*.py'`. Kontrollér ændringer i brugerfladen ved mobilbredde.
- Ved afslutning opdateres relevante dokumenter og [ændringsloggen](CHANGELOG.md). Registrér udviklingssessionen i Notion med dato, begrundelse, testbevis, blokeringer og næste handling. Opdatér Next Action. Kontrollér gemte værdier.
- Oplys gren, ændringer, faktiske testresultater og eventuelt behov for handling. Del aldrig private loguddrag, hemmeligheder eller personlige profiler i offentlige filer.
