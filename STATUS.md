# Status 17. december 2026

Fase 1 er aktiv. Start med [projektkrav](PROJECT.md) og [udviklingsplan](ROADMAP.md). README indeholder også en ældre tjekliste.

## Dokumenteret

- [Kapacitetsprøve](https://github.com/Blood3000/morgenavisen/commit/6bd28d57b8e6898cbc19e33ed44ed92c55c9bea5) viser fem resuméer, ét direkte udtræk og fire med supplerende søgning. En lille prøve dokumenterer ikke daglig kapacitet.
- Opsætningsrapporten fra Codex angiver 18 beståede tests og mobilkontrol i Chromium med medfølgende data. Cloudmiljøet er publiceret. Rapporten dækker ikke liveindsamling.

## Næste kontrol

Kontrollér seneste [GitHub Actions](https://github.com/Blood3000/morgenavisen/actions), fallback-validatoren og de planlagte opgavers faktiske status før nye kørsler. Sammenhold RSS-opdateringen kl. 04.30 med planlagt prøve kl. 05.00 dansk tid. Kontrollér friske data og særskilt testgren.

Planen er op til 80 unikke artikler fra de seneste 24 timer fordelt på kilder uden politifeeds i stikprøven. Verificér et reelt kildebaseret batch, herunder evidens og automatisk overførsel af resuméer. Registrér manglende resultater særskilt. Syv dages stabil drift er ikke dokumenteret her.

## 15. december · 1A/1B på dev/avis-1ab

[13 korte RSS-historier](reader/README.md) fra 14. december. 609 ord inkl. titler, ca. tre minutter. Intet aktuelt livefeed. 86 friske kandidater inkl. lokale kilder. 23 test bestået, mobilkontrol ved 360 px. [Byg lokalt](reader/BUILD.md). Lokal prioritering er en første regelbaseret prøve. Næste skridt er bredere kildedækning, en hel læseudgave og måling af godkendte resuméer fra stabilitetstesten. Ingen ændring af planlagte kørsler.

## 15. december · Mobilprøve

16 historier med RSS-resumé og adskilt redaktionel baggrund fra 14/12. 3.200 ord inkl. titler. Separat privat prøve med originalt layout, arkivvejr og lokale bogmærker. 23 Python-test OK. Simuleret DOM i Node kontrollerede sektioner, gem, genindlæs, fjern og vejr. Den nye version mangler visuel mobilkontrol. Næste skridt er læserfeedback og test med ny dagsleverance.

Mobilprøven bruger nu sammenklappet redaktionel baggrund. Test i simuleret DOM dækkede markering, kommentar, artikelskift, eksport og sletning. Ingen automatisk overførsel.

Mobilprøven har ny navigation. 23 Python-test og jsdom-prøve med de 16 historier bestod, herunder sommertid, datofelt, feedback, dialogens reservevisning og returposition. Visuel test på telefon udestår.

## 16. december 2026 · Første stabilitetsdag

Test A stoppede efter genkontrol kl. 05.05 dansk tid. Ingen daggren eller PR, så B blev ikke udløst. Seneste [RSS-kørsel](https://github.com/Blood3000/morgenavisen/actions/runs/49676054945) leverede 00.41. Årsag til manglende kørsel kl. 04.30 er uafklaret. Dag 1 er blokeret.

På dev/avis-1ab kontrollerer scripts/morning_check.py en lokal fil og kan efter kl. 04.30 dansk tid forsøge én isoleret genindsamling med --retry. Uden flag er det en offlinekontrol. Angiv input og en ledig filsti uden for projektet. Output er private arbejdsdata. Prøvegrænserne er fem unikke URL'er fra tre udgivere inden for 24 timer uden de to lokale politifeeds. Tidsstemplet for indsamlingen beviser ikke alene, at kilderne har nyt indhold. Ingen tilkobling til automatiseringer, ingen publicering.

31 test bestået. Den virkelige fil blev afvist. I en separat simulering med samme indhold og hypotetisk nyt indsamlingstidspunkt kl. 05.05 var 77 URL'er fra seks udgivere inden for tidsvinduet. Ingen frisk indsamling er dokumenteret ved dette forsøg.

## 16. december 2026 · Isoleret liveprøve

[GitHub Actions 49742708805](https://github.com/Blood3000/morgenavisen/actions/runs/49742708805) kørte på dev/avis-1ab med den ældre fil fra udviklingsgrenen som udgangspunkt. Indsamling og kontrol tog 12 sekunder. 227 grupper, 80 unikke URL'er fra de seneste 24 timer efter fravalg af lokale politifeeds og fem udgivernavne efter sammenlægning af DR- og BBC-feeds. To kildefejl. Midlertidige arbejdsdata blev slettet efter optælling. Cloudmiljøets separate lokale forsøg kunne ikke hente feeds. 31 enhedstest bestod.

Forsøget tester indsamling ved for gammelt input. Det tester ikke en planlagt start, AI-behandling eller levering. Ingen tilkobling til A/B eller produktion. Workflowet reagerer kun på en ændring af sin egen fil på udviklingsgrenen.

[Kontrol 49742886251](https://github.com/Blood3000/morgenavisen/actions/runs/49742886251) gav 257 grupper, 82 friske URL’er og fem udgivere. NASA svarede HTTP 429. Første prøves to fejlkilder er ukendte. Undgå hurtig gentagelse. Næste skridt er at afprøve separat håndtering af kilder med hastighedsbegrænsning og overførsel til redaktionel behandling.

## 16. december 2026 · Kort 01, isoleret overlevering

Genskab lokalt med Python 3.11+ og de to historiske data/news.json fra main gemt uden for projektet. Kør `python -B scripts/rehearse_handoff.py TIDLIG SEN`. TIDLIG er 583b87b0ceb575e0b595e03f4b74cae4f35b7eda (00.41 dansk tid). SEN er 9c25dd5c067519b887482314b6820a164d2f3a06 (11.51), brugt som erstatning for en reserve med dens eget tidspunkt som ur. Ingen konklusion om tilgængelighed kl. 05.

87 friske adresser fra seks udgivere. 80 udvalgt. Lokal model af B's metadata sammenholdt navn, titel, URL og dato. 40 matchede TIDLIG, så hele pakken blev afvist. Alle 80 matchede SEN. Artikelnetværk bevidst afbrudt, alle krævede videre research. Ingen AI, PR, artifact eller publicering. Ægte B kræver fortsat fastlåst main og kan ikke bruge en løs reservefil.

36 test bestået. Simuleret 429 med Retry-After giver pause pr. vært i samme sekventielle prøve. Tre andre udgivere leverede seks kandidater. Fire URL'er eller én udgiver gav stop. Ingen vedvarende pause på tværs af kørsler. Næste isolerede prøve skal binde en uændret reservefil til den verificerede kørsel, kontrollere SHA256 og afvise filbytte. Bevar eksisterende A/B.

## 16. december 2026 · 01 · Isoleret overførsel bestået

[GitHub Actions 49820521343](https://github.com/Blood3000/morgenavisen/actions/runs/49820521343) på ef0c5c3 (dev/avis-1ab) fuldførte send, receive og report. En ny RSS-indsamling gav 80 accepterede poster fra seks udgivere. Kun navn, titel, URL og udgivelsestid pr. post blev sendt. Ingen artikeltekst, AI, produktionsændring eller publicering. Midlertidig GitHub-fil 17011445475 med én dags opbevaring.

Modtageren kontrollerede SHA256 fra afsenderjobbets separate output, kørsel, forsøg, workflow, gren, repo, commit, alder og kildekrav. Ændrede bytes og et forkert kørselsnummer blev afvist. Prøvens 30 minutters grænse for overførsel er foreløbig. Den beskytter mod forsinket levering sammen med datokontrollen. Tilliden forudsætter et godkendt afsenderjob.

41 lokale test bestod, herunder ombytning med anden gyldig fil. Historisk kontrol gav stop for 00.41 og 80 fra seks udgivere for 11.51 ved filernes egne tidspunkter. Workflowet starter kun ved ændring af sin egen fil på udviklingsgrenen. Den igangværende stabilitetsprøve bruger stadig main. Før drift kræves særskilt integrationstest af faktisk redaktion, herunder manglende resultater og afvisning af ukendt oprindelse.

## 16. december 2026 · 04 · Kontrol af danske resuméer

Isoleret prøve med scripts/summary_audit.py. Kør `python -B scripts/summary_audit.py data/news.json data/capacity-probe-5.json` fra udviklingsgrenen. Gentag med data/news.json fra 583b87b i en separat fil som eneste argument. Ingen udgivelse eller ændring af A/B.

- 262 af 262 poster i filen fra 00.41 gentog overskriften. Alle blev stoppet efter normalisering. Det er en kontrol af gentagelser, ingen måling af alle faktuelle fejl.
- Blandt fem tidligere resuméer manglede to originaler i det lokale arkiv, og én manglede RSS-beskrivelse. De tre blev stoppet. Supplerende links blev ikke hentet. To kræver gennemgang. NASA-uddraget støtter nummer 79 og 20 nye underskrivere i 2026, men datoen bør bekræftes i originalen. Uddraget om genterapi dokumenterer hverken 6.000 behandlede eller den konkrete FDA-vurdering. Uafklaret betyder ikke modbevist.
- To nye prøveformuleringer blev sammenholdt med gemte RSS-uddrag. The Guardian angiver 1963 som sidste sikre observation af eskimospoven. Nordsjællands Politi omtaler fire anholdte og sigtede. Begge fik ekstra markeringer for store begyndelsesbogstaver. Markeringerne er læsehjælp og kan være falske alarmer, især ved oversættelse.
- 48 lokale test bestod. Ændringer af tal, klokkeslæt, ugedag, sted og organisation gav markeringer. Ombyttede tal, negation og en opfundet årsag gik uden om ordkontrollen. Alle tre blev tilbageholdt, da den tidligere gennemgang ikke gælder ændret tekst. Ingen automatisk semantisk verifikation.
- I Chromium ved 360 og 390 px med en lokal prøveudgave var resuméet synligt og baggrunden lukket. Ved åbning var AI-mærkning og forklaring synlige. Ingen layoutændring.

Status stop kræver rettelse eller bedre dokumentation. Hold kræver redaktionel gennemgang. Reviewed kræver en separat betroet beslutning om præcis titel, resumé og kildeversion. Et hash dokumenterer kun versionslighed. Ingen status aktiverer udgivelse. Næste trin er at knytte flere konkrete kildeuddrag til påstande fra B og afprøve uafhængig kontrol før integration.

## 16. december 2026 · 04 · Dokumentation pr. udsagn

Rettelse til første kontrol. Begge BBC-originaler findes i arkivet med RSS-parametre. Efter snæver URL-rettelse har fire af fem originaler beskrivelser. DR mangler stadig beskrivelse. Andre parametre, artikel-id og fragmenter bevares.

Genskab fra roden med `git show 61e03ba615db243e2ffc8dbd7af55a901012cb35:data/news.json > /tmp/earlier-04.json` i en klon med historik og derefter `python -B scripts/claim_audit.py /tmp/earlier-04.json`. Brug en ledig fil. tests/claim_reviews.json rummer en redaktionel prøvebedømmelse af 18 tekststykker, hvor nogle rummer flere oplysninger. 2 understøttet, 5 delvist, 11 uden tilknyttet RSS-belæg. Alle fem resuméer holdes tilbage. Det er en lille historisk prøve. Manglende belæg betyder ikke modbevist.

- Meta. BBC og The Guardian dokumenterer genoprettelse. The Guardian underbygger titusinder. Kort prøveformulering: »Meta oplyser, at Instagram, Facebook og WhatsApp virker igen. Ifølge The Guardian meldte titusinder om problemer.« Udelad påstanden om afvist cyberangreb.
- Geminiderne. BBC forudsagde maksimum 14. december. Det dokumenterer hverken en observeret top eller 50 meteorer i timen.
- Artemis. NASA bekræfter underskriver nr. 79 og rekord med 20 nye lande i 2026. Tjek den præcise dato særskilt.
- Pirattaxaer. Ingen brugbar DR-beskrivelse. Politiets supplerende uddrag understøtter, at ingen pirattaxaer blev fundet under indsatsen.
- Genterapi. RSS nævner risiko, men giver ikke grundlag for FDA-vurderingen eller 6.000 behandlede.

[Supplerende kildeprøve](https://github.com/Blood3000/morgenavisen/actions/runs/49827768687) er adskilt fra RSS-optællingen. Lokalt afviste netværket opslagene. Af syv offentlige referencer gav politiet, NASA om Artemis og BBC korte tekstfund. BBC nævner et teknisk problem. FDA-linket gav 404, Nature omdirigering eller adgangsbegrænsning, Reuters 401 og NASAs meteorside intet match på søgemønstret.

57 test bestod. Koden kontrollerer sammenhængende tekst, eksakte uddrag, kildeversion og særskilt vurdering. Den afgør ikke selv betydning eller kildeuafhængighed. Ingen udgivelse. Næste trin er at gemme tilskrevne uddrag under research i en separat B-prøve og vurdere omskrevne tekster på ny.

## 16. december 2026 · 04 · Fem omskrivninger

Brug samme historiske fil som ovenfor fra 61e03ba og udviklingsgrenens data/news.json fra ddf2278. Kør `python -B scripts/replay_rewrites.py /tmp/earlier-04.json`. Prøvetekster og begrundelser ligger i tests/rewrites.json. tests/rewrite_decisions.json fastholder Sagas nye redaktionelle vurderinger separat. Der er ingen automatisk godkendelse eller uafhængig andenlæser.

Oprindeligt blev alle fem tilbageholdt. Efter forkortelse og fornyet vurdering er syv af otte nye tekststykker knyttet til eksakte uddrag, fordelt på fire komplette resuméer. Teksterne har ændret omfang. Det er ikke en måling af øget faktuel korrekthed. Alle er historiske eksempler.

- Meta og Artemis kan bruges som korte, kildebelagte eksempler. Tallet over 40.000 gælder Instagram.
- Geminiderne var en prognose, ikke en bekræftet observation. Ingen aktuel nyhed.
- Politiets korte uddrag er gemt med kilde og hentetid. Uden bekræftet udgivelsestid forbliver resuméet tilbageholdt.
- Genterapi er et referat af Ingeniøren. Indhent medicinsk primærkilde før brug. Udelad udokumenteret årsag, antal behandlede og FDA-vurdering.

62 test bestod. Gamle vurderinger kunne ikke godkende omskrivninger. En ændret prognose og en ny kausal overskrift mistede godkendelsen. Næste trin er en adskilt prøve på nye historier med selvstændig efterkontrol og dokumentation for tid og relevans. Ingen ændring af produktion eller syvdagesprøve.

## 16. december 2026 · 04 · Nye historier

Brug udviklingsgrenens data/news.json fra e9b64fa som tidligere grundlag. Hent data/news.json fra 642a966810789ea57633b5e2af22eb17311fb6f1 i en separat fil, og kør `python -B scripts/fresh_review.py FIL`. Filens SHA256 kontrolleres. Første friske URL pr. RSS-feed, som ikke var i den tidligere fil, undtagen politiets særkilder. Ni feeds, seks udgivernavne efter sammenlægning af DR og BBC. En URL er ikke garanti for en ny begivenhed.

Arkivtid 14.44 UTC, ny kontrol 16.58 UTC. Syv kandidater efter Sagas egen kildegennemgang. BBC Science var over 24 timer ved den nye kontrol. DR havde kun en overskrift. Samme CPR-tekst hos Version2 og Ingeniøren tæller ikke som uafhængig bekræftelse. Sammenligningen kan advare om ens tekst, ikke garantere uafhængighed. Kandidat betyder hverken aktuelt publicerbar eller uafhængigt verificeret.

Otte redigerede kopier kontrolleret ved arkivtid før udløb. Eksisterende ordkontrol gav nye advarsler ved tre navne og to tal, men ikke ved uden/med, indsat negation eller små/store. Alle otte mistede deres versionsbundne vurdering. En førstegangsfejl kan stadig godkendes af en uopmærksom læser. Prøven er ikke blind. Ingen model har uafhængigt efterprøvet teksterne. tests/fresh_review.json gemmer prøveformuleringer, ændringer og vurderinger fra samme redaktør.

68 lokale test bestod. Ingen drift eller udgivelse. Næste tekniske trin er prøver med fejl i første udkast før nogen vurdering.

## 16. december 2026 · 04 · Separat efterkontrol af første udkast

Afprøvet med MoritzLaurer/mDeBERTa-v3-base-mnli-xnli på CPU i et særskilt GitHub-job med læseadgang. Kun udviklingsgrenens egen workflowfil udløser prøven. Ingen API-betaling, udgivelse eller ændring af A/B. Kræver download af model og pakker. Daglig drift, kvoter og hastighed ved større mængder er ikke afklaret.

14 par bestående af 8 tidligere RSS-eksempler og 6 konstruerede udfordringer. Hvert af de 28 modelkald ser kun ét uddrag og én tekst. Modellen får ingen facitliste, tidligere godkendelse eller anden version. Den sammenligner tekst med tekst, ikke med virkeligheden. Kun modellens stærkeste kategori "entailment" tæller som støtte. Neutral sendes til kontrol ligesom modsigelse. Dermed er tilbageholdelse ikke nødvendigvis en påvist fejl.

[Første kørsel](https://github.com/Blood3000/morgenavisen/actions/runs/49859395955) uden mediets navn tilbageholdt 7 af 8 ændrede nyhedsudkast og 7 af 8 korrekte. Alle seks konstruerede par blev klassificeret som forventet. Micah blev til Michael uden advarsel. Talreglen alene gav ikke yderligere beskyttelse. En ekstra regel om navne med flere led blev udviklet efter dette fund og skal valideres på nye eksempler.

[Anden kørsel](https://github.com/Blood3000/morgenavisen/actions/runs/49859777984) brugte samme modelrevision 8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c med medienavn fra kildens domæne. Alle 8 korrekte nyhedsudkast gik videre og 6 af 8 fejl blev markeret som modsigelser. 8,8 ændret til 8,9 og Micah ændret til Michael slap igennem. De 6 konstruerede par var uændrede og gav samme resultat. Kombination med tal og navne stoppede alle 14 fejl uden at standse de 14 referenceudkast på dette sæt. Det er en efterfølgende tilpasning på samme data. Ingen garanti for automatisk faktatjek. Afprøv fastlåste regler på en ny stikprøve før beslutning.

Gentag optælling uden modeldownload med `python -B scripts/score_second_read.py tests/nli_plain.txt` og tilsvarende for tests/nli_publisher.txt. Filerne er resultatlinjer fra de to job. ID 0–7 er nyheder, 8–13 konstruerede. Andet tal er 1 for reference og 0 for ændret tekst. 74 lokale test bestod.

## 16. december 2026 · 04 · Fastlåst kontrol på nye historier

[GitHub Actions 49863934708](https://github.com/Blood3000/morgenavisen/actions/runs/49863934708) på 1f2206c. Forventede svar, modelrevision og regler lå fast før kørsel. 16 udvalgte URL'er fra seks medier. Alle 16 uddrag kontrolleret ordret mod data/news.json i 642a966810789ea57633b5e2af22eb17311fb6f1. Ingen URL fra den første modelprøve. Samme arkivdag, udvalgt til sprogtest. Ingen konklusion om repræsentativitet eller aktuel udgivelsesværdi.

Hvert par i tests/holdout04.json indeholder URL, medie, uddrag, reference og ændret tekst. Modellen får medie og uddrag samt ét udkast ad gangen. Kun entailment går videre. Identiske regler og kode fra 1cca617 til model, navne og tal. Saga valgte eksempler og skrev facit. Prøven måler overensstemmelse med uddrag, ikke om kilden selv har ret.

Resultat fra 32 udkast. Uden ekstra regler afviste modellen 10 fejl som modsigelser og sendte én til kontrol som neutral. Navnetjekket fangede yderligere to fejl (Jake/James og Patrick/Peter). Talkontrollen gav ingen ekstra træffere. Samlet blev 13 af 16 fejl tilbageholdt og 0 af 16 referencer fejlagtigt standset. Den tidligere prøve med 14 af 14 fejl fanget blev ikke gentaget på nye eksempler.

Tre fejl gik videre (nulbaserede indeks i filen). Nr. 4 bytter dagen efter med dagen før. Nr. 6 ændrer 30 pund til 22 pund. 22 findes i kilden som antal millioner husstande. Reglen sammenligner tal uden enheder eller roller. Nr. 14 bytter nordlige med sydlige Indien. Alle tre fik modellens støtte. Brug kun som hjælp til prioritering af efterkontrol. Undlad automatisk godkendelse. Næste forsøg bør følge tal med enheder og kontrollere rækkefølge og sted i en særskilt prøve. Bevar denne måling som reference.

Gentag optælling med `python -B scripts/holdout04.py tests/holdout04.txt`. Filen indeholder de 32 resultatlinjer fra job 153655895779. 78 lokale test bestod. Ingen publicering eller ændringer af A/B.

## 16. december 2026 · 04 · Tal, tid og retning

[Isoleret kørsel](https://github.com/Blood3000/morgenavisen/actions/runs/49869260940) på e6e018a. Samme model som før. Den supplerende kontrol i scripts/context04.py sammenholder beløb, udvalgte enheder og størrelsesordener samt ord for før/efter og verdenshjørner på dansk og engelsk. Det er advarsler til redaktionen. Stednavne, modtager, begivenhed og retning knyttes ikke generelt sammen. Tvetydige tusindtalsseparatorer springes over i enhedstjekket.

Genafspilning med de gemte modelresultater fra de 16 tidligere historier gav 16 af 16 fejl tilbageholdt mod før 13. Ingen af de 16 referenceudkast blev stoppet. Disse tre fejl indgik i udviklingen. Det er en regressionstest.

Særskilt prøve med 15 konstruerede par (5 pr. kategori) i tests/context04.json, fastlagt før modelkørsel. Reglerne alene markerer 12 fejl og 2 korrekte omskrivninger. De overser ombytninger, når begge værdier allerede findes i kilden. Ved omvendt perspektiv kan før/efter eller øst/vest skifte uden en faktuel fejl.

Samlet på de nye par med model og øvrige regler. Før 12 af 15 fejl tilbageholdt og 2 af 15 falske alarmer. Efter 14 af 15 fejl tilbageholdt og 3 af 15 falske alarmer. To ekstra fund var 40 pund i stedet for 18 og ombyttede kilometer og minutter. Fejlen der slap igennem var regn i syd i stedet for nord. Begge steder fandtes i teksten. Korrekte udkast om 4 procent, debatten før afstemningen og søen øst for byen blev standset. Kun sidstnævnte er en ny falsk alarm. Genskab med `python -B scripts/context04.py tests/context04.txt` fra projektroden. Første to linjer er den gamle prøve, sidste to er den nye. 84 lokale test bestod.

Beslutningsgrundlag. Afslut denne runde af regeludvikling. Afprøv som læsestøtte i én isoleret prøveavis. Kontrollér stadig alle udkast mod kilden, også dem uden advarsel. Vis belæg og advarsler separat for redaktionen. Registrér rettelser, fravalg og tidsforbrug. Ingen automatisk godkendelse eller ændring af A/B, produktion eller publiceret layout.

## 16. december 2026 · 04 · Isoleret generalprøve

Af 267 RSS-poster fra 16. december kl. 15.44 blev 21 udvalgte resuméer gennemgået mod titel og uddrag. Modellen fandt støtte til alle 21. Regler gav otte navnemarkeringer og én talmarkering. To resuméer blev justeret efter gennemgang (anke og donation). To uden markering blev fravalgt (uklar musikplatform og uafklaret årsag til vingebrud). 19 historier fra seks afsendere, 3.027 ord med baggrund. Ingen uafhængig fuldtekstkontrol. Modellen vurderede kun første resuméer, ikke baggrund eller slutrettelser.

[Kontrolkørsel](https://github.com/Blood3000/morgenavisen/actions/runs/49873274290) ca. 57 sekunder inkl. installation. Ca. otte minutter fra start til privat prøve inkl. redigering. 84 Python-test bestod. Simuleret læser kontrolleret for 19 kildevinduer, navigation, feedback, bogmærke, vejr og seks positive historier. Visuel mobilprøve udestår. Behold kontrollen som støtte. Ingen automatisk godkendelse, ingen ændring af drift eller A/B.

## 17. december 2026 · 02 og 03 · Dag 2

[Daily edition](https://github.com/Blood3000/morgenavisen/actions/runs/49975203932) var planlagt kl. 01 dansk tid. GitHub oprettede og startede kørslen 05.22.48 og afsluttede 05.23.11. Filen blev skrevet 05.23.05, [Pages](https://github.com/Blood3000/morgenavisen/actions/runs/49975250391) afsluttet 05.23.50. Forsinkelse før start, årsag ukendt. Separat RSS validation planlagt 04.30 var endnu ikke registreret for den 17. december ved kontrollen.

A startede 05.04.32 og stoppede 05.06.30 med gårsdagens fil fra 15.44 (13 t 20 min gammel). Ingen daggren, ingen B-kørsel, 0 artikler behandlet i testen og intet resultat. Dag 2 blokeret, 0/2 gennemført. Hverken A eller B publicerer på main. Den gamle AI-fil fra 14. december matcher hverken gårsdagens eller dagens RSS. Ingen af de to RSS-filer har selvstændige resuméer.

Isoleret genafspilning med 642a966 og 5e2d56c. Første tjek 05.04.32, derefter hvert femte minut. Ved 05.24.32 accepterede scripts/late_delivery.py 111 friske adresser fra seks afsendere efter de eksisterende kriterier. Én fil til gennemgang, gentagelse afvist. 88 test bestod. Kræver genindlæsning af ny fil ved hvert forsøg. Ingen automatisk redaktion eller udgivelse aktiveret. Næste forsøg bør teste tidlig reserveindsamling, da genforsøg alene ville være for sent til 05.20.

## 17. december 2026 · 20B og 20C

[20B](https://github.com/Blood3000/morgenavisen/actions/runs/50043252290) er et isoleret forsøg på dev/avis-1ab. Et eksternt push blev indledt 11.33.45 UTC, kørslen oprettet 11.33.54 og RSS-filen færdig 11.34.09. 266 opslag og ingen rapporterede kildefejl. ZIP hentet og SHA-256 kontrolleret. 96 unikke kildeadresser havde en beskrivelse og et tidspunkt inden for det seneste døgn. Ingen måling af uovervåget levering endnu. Ved genprøve ændres kun tests/start20.txt. Workflowet har læseadgang, benytter tom arbejdsmappe og afleverer rss20 med én dags opbevaring. Ingen ændring af main eller stabilitetstest.

20C lokalt med samme fil og midlertidig SQLite. Afbrydelse inden commit efterlod køposten åben, næste proces registrerede 266 opslag, gentagelsen oprettede ingen ny række. Forudsætter varigt fælles lager. Ingen afprøvning hos Render. 88 regressionstest bestået.

## 17. december 2026 · Isoleret kildetest 17 og 18

13 versioner af data/news.json, 11.–16. december. 3.303 kildeposter, 669 forskellige adresser. Ingen match på de 500 DOI fra [Blacklight](https://blacklight.science/posts/papers-report-rng-data/) eller de valgte søgeord. Historikken begynder efter originalens første døgn. Årsag ukendt. Reproduktion fra projektroden med lokale filer navngivet efter de første syv tegn i hvert commit-id samt .json, se scripts/archive17.py. Kør python scripts/archive17.py MAPPE tests/coverage17-dois.json. DOI er kontrolnøgler. Brug ikke listen som bevis på snyd.

[Feedprøve](https://github.com/Blood3000/morgenavisen/actions/runs/50082327951) og [normalisering](https://github.com/Blood3000/morgenavisen/actions/runs/50082806809). I den samtidige prøve havde eksisterende ni feeds 114 forskellige adresser med tidsstempel under 24 timer. STAT havde 16 (11 STAT+), Ars Technica 8, Retraction Watch og Science 0. Nature havde fem dateret samme dag uden klokkeslæt. Nature og Science krævede navnerum og anden felthåndtering. Kontroller vilkår og gentag over flere dage inden beslutning. Ingen ændring i produktion. 88 regressionstest bestod.
