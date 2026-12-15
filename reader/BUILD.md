# Lokal prøve

Kør fra projektroden med Python 3.12. Brug separate mapper til arbejdsdata og publicering uden for Git. Profilen er privat JSON med listerne `area` (stednavne) og `topics` (søgeord).

    python scripts/paper.py data/news.json ../state ../output ../profile.json --demo

Første kørsel bygger archive.json og queue.json i state. Manglende godkendelser stopper udgivelsen. Læg reviews.json samme sted og gentag. Nøgler fra queue.json knytter en redaktionel godkendelse til præcis én kildeversion.

    {"ID":{"VERSION":{"approved":true,"event":"samme-nøgle-for-samme-begivenhed","title":"Dansk titel","summary":"Kildebaseret tekst","section":"Energi","positive":false}}}

Brug samme event på tværs af kilder for at vælge én udgave af historien. Kontrollér altid kilden inden godkendelse. Sociale tip kræver selvstændig dokumentation og må aldrig markeres som godkendte alene. Arkivet indeholder kildetekst. Begræns adgang og opbevaring. Brug kun én skriveproces.

Demo skriver kun demo.html og README.md. Uden demo kræves desuden 15–20 min ved 200 ord/min, positiv historie, frisk indsamling og ingen rapporterede kildefejl. Begge kræver fem historier og tre kildenavne. Filer udskiftes atomisk. Der er endnu ingen automatisk godkendelse, daglig kørsel eller ændring af den eksisterende avis. Det indbyggede eksempel kan læses direkte i README eller hentes som demo.html og åbnes i en browser. Bogmærker i læseren kræver samme browser og websted med lokal lagring.
