# Morgenavisen

Personlig, reklamefri digital morgenavis.

## Krav
- Mobilvenlig sektionsmenu med nyheder vist med billede (hvor tilladt), titel og kort opsummering.
- Fungerende scrolling og navigation på mobil.
- Én kilde: direkte link til originalartiklen.
- Flere kilder: »Se alle kilder (N)« åbner en samlet oversigt med medienavn, artikeltitel, publiceringsdato (hvis tilgængelig) og direkte link til hver originalartikel.
- Alle og kun de kilder, der faktisk ligger til grund for opsummeringen, skal angives.
- Ingen nødvendige betalte API'er eller løbende driftsudgifter.
- Respekter ophavsret og kildernes adgangsvilkår.

## Foreslået arkitektur
Gratis RSS-feeds → normalisering → gruppering af historier → opsummering → JSON → mobilvenlig webapp/PWA.
GitHub Actions og GitHub Pages undersøges som gratis drift inden for deres kvoter. Automatisk opsummering uden betalt AI-API er endnu ikke afklaret.

## Roadmap
- [x] Repository oprettet
- [x] Indledende krav dokumenteret
- [ ] Test gratis RSS-kilder og metadata
- [ ] Implementer nyhedsindsamler
- [ ] Afprøv gruppering og gratis opsummering
- [ ] Implementer nyhedsvisning og kildeoversigt
- [ ] Test mobilnavigation og scrolling
- [ ] Automatiser opdatering

## Status
11. december 2026: Tidlig brugerfladeprototype afprøvet i chatten. RSS-indsamling, opsummering og automatisk drift er endnu ikke verificeret.

## Vejrudsigt
- Vejrdata fra MET Norway (Yr), via Locationforecast API, under gældende vilkår.
- Foreslået: dagens timeprognose og 7-dages udsigt med temperatur, nedbør, vind og vejrikoner.
- Valgfri lokalitet, foreslået standard Helsingør.
- Kildehenvisning og tidspunkt for seneste opdatering.
- API-identifikation, caching og licenskrav skal overholdes.
- [ ] Verificer API-vilkår og implementer vejrindsamling.

## Version 0.2 – 11. december 2026
- Første RSS-test: BBC 25, DR 20, NASA 10 gyldige poster (55 før deduplikering), bekræftet i Actions-log.
- Fire yderligere RSS-feeds tilføjet som kandidater; tilgængelighed og genbrugsvilkår afventer verificering.
- Konservativ titelbaseret gruppering inden for samme sektion og 24 timer. Tre automatiske enhedstests tilføjet. Tværsproglig gruppering og egentlig AI-opsummering er ikke implementeret; headline_digest er kun en samling overskrifter.
- MET Norway Locationforecast-indsamler tilføjet med Helsingør som foreløbig lokalitet, identifikation, cache og licensmetadata. Ingen livekald før ejeren har accepteret https://docs.api.met.no/doc/TermsOfService. Aktivering kræver MET_TERMS_ACCEPTED=true samt vedvarende cache i driftsmiljøet. Ingen planlagt vejrworkflow endnu.
- Ny Actions-test konfigureret; resultat endnu ikke verificeret. Ingen færdig brugerflade eller publicering af data endnu.

## Verificering og vejraktivering
- RSS validation #3: alle 7 feeds leverede i alt 183 gyldige poster før deduplikering. Alle 3 grupperingstests bestået.
- Projektejer har accepteret MET API-vilkårene 11. december 2026.
- Vejrworkflow aktiveret hver tredje time ved minut 23 UTC, med vedvarende cache i data/weather.json, betingede HTTP-kald og kilde-/licensmetadata. Første livekørsel afventer verificering. Vejrvisning i brugerfladen er endnu ikke implementeret.

## Daglig udgave og brugerflade
- Den tidligere tretimersplan er erstattet af én daglig kørsel kl. 04.30 Europe/Copenhagen (mål: klar kl. 05.00; GitHub kan forsinke planlagte kørsler). Manuel kørsel er også mulig.
- Daglig workflow indsamler nyheder og vejr og gemmer JSON i repository. Publicering via Pages skal verificeres; commits fra standard Actions-token udløser ikke nødvendigvis Pages-build.
- Eksisterende mobilprototype er koblet til JSON, med sektionsmenu, læsevisning, kildeoversigt og time-/7-dages vejrvisning. Ingen rigtige artikelbilleder eller AI-resuméer endnu. Gemte/læste markeringer nulstilles ved ny udgave for at undgå forkert indeksmatch.
- Workflow og brugerflade er endnu ikke end-to-end-testet; tidszoneunderstøttelse, første live vejrdata og publicering af daglig udgave skal verificeres.

## Første samlede udgave
Daily edition #2 (11. december 2026): 174 historier, 86 prognosepunkter, 7 fungerende feeds og 3 beståede enhedstests. Data gemt på main. Denne README-commit udløser en ny Pages-build ved branch-baseret publicering. Offentlig visning er endnu ikke verificeret; fremtidige automatiske data-commits kræver særskilt Pages-publicering.

## Grafisk vejrudsigt
- Yr-inspireret SVG-visning med fælles tidsakse, vejrsymboler, temperaturkurve, nedbørssøjler og vindkurve.
- Valg mellem 24 timer og 7 dage, vandret scrolling og dansk lokal tid.
- Nedbør vises pr. tilgængeligt prognoseinterval (1 eller 6 timer); ingen opdigtede vindstød eller usikkerhedsintervaller.
- Ingen eksterne grafbiblioteker eller ekstra driftsudgifter. Vejrsymboler er foreløbige emoji. Mobilvisning afventer praktisk test.

- Mobilfeedback: grafhøjde reduceret fra 390 til 130 px; kompakte kontroller og skift mellem graf og tabel, med lokalt gemt visningsvalg. Begge understøtter 24 timer og 7 dage. Tabel kan scrolles i et begrænset felt. Afventer mobiltest af læsbarhed og samlet sektionshøjde.

- Yr-inspireret revision: separat dato og klokkeslæt, faste Y-akser, heltalsskalaer, dag/nat-symboler, temperaturfarve ved frysepunktet, blå nedbørssøjler, lilla vindkurve med betingede vindstød, diskret kurvefyld og signaturforklaring. Lokal dansk opdateringstid. Grafhøjde 150 px plus signatur; mobiltest og publicering afventer. Vindstød vises kun hvis tilgængelige i data.

- Fælles kompakt vejrdiagram (150 px): tre faste, uafhængige farvekodede skalaer med heltal, rød temperaturkurve, blå nedbørssøjler pr. prognoseinterval og lilla vindkurve med eventuelle vindstød. Store gentagne SVG-baggrundsikoner med 30 % opacitet. Tabelvisning og 24 timer/7 dage bevaret. Temperaturkurven er ensfarvet for at matche sin skala. Mobiltest og Pages-publicering afventer verificering.

- Baggrundsikoner kan slås til/fra med knappen Ikoner i grafvisningen. Standard er fra; valget gemmes lokalt. Vejrsymboler langs tidsaksen og signaturforklaringen bevares.

- De tre faste skalakolonner er komprimeret fra 76 til 60 px uden at reducere skriftstørrelsen.

- Swipe: vandret swipe i begge retninger lukker læsevisningen; lodret swipe på hero-billedet skifter artikel, mens resten af artiklen kan scrolles normalt. Afventer mobiltest.

## Deludgave 12. december 2026
100 AI-behandlede overskrifter fra 11. december-data. De sidste 20 har oversat titel uden særskilt resumé. UI forsøger at validere Git blob SHA og kildeobjekter før visning, skjuler dokumenterede frasorteringer og viser resterende RSS-poster. Ved fejl vises rå RSS. Mobiltest og Pages-publicering er ikke verificeret. Ingen betalt API.
