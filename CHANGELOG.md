# Ændringslog

## 2026-12-15

- Samlet arbejdsregler, redaktionelle krav, tre udviklingsfaser og status for nye Codex-opgaver.
- Præciseret geografisk relevans i fase 1. Filteret er endnu ikke ændret som led i denne dokumentation.
- Ingen ændringer i programkode, nyhedsdata eller automatiseringer.

### Isoleret prøve 1A/1B

- Tilføjet separat arkiv, versionsbestemte godkendelser, profilprioritering og kontrol før udgivelse.
- Tilføjet mobil læseprøve med lokalt gemte artikler og fem nye tests. Den eksisterende forside er uændret.

- Mobilprøve med separat arkivprognose, lokal prioritering, Godt nyt og baggrundstekster. Ingen produktionsændring.

- Mobilprøve: Sammenklappet AI-baggrund. Markering og valgfri kommentar gemmes lokalt pr. tekstversion og medtages i feedbackeksport v2.

- Fast bundmenu, avisikoner med tommelfingre, hus med retur til læseposition, kildepopup og dansk publiceringstid i mobilprøven.

## 2026-12-16

- Tilføjet isoleret kontrol af morgenfil og valgfrit genforsøg med otte tests. Eksisterende plan og produktion er uændret.

- Isoleret liveprøve af RSS-reserve med læseadgang, antal og begrænset fejlrapportering på dev/avis-1ab.

## 2026-12-16 · Kort 01

- Tilføjet separat offlineprøve af reserve, kildepause og modtagerkontrol med fem nye test. Se STATUS.md for reproduktion og begrænsninger. Ingen ændring af driftskode, data eller planlagte opgaver.

## 2026-12-16 · Kontrolleret reserveoverførsel

- Tilføjet separat prøve med to GitHub-job, SHA256, kontrol af kørselsidentitet og fem lokale test. 80 poster modtaget, to negative kontroller afvist. Ingen ændring af de planlagte opgaver.

## 2026-12-16 · 04 · Redaktionel kontrol

- Tilføjet separat kontrol af overskriftsgentagelser, kildegrundlag og ændrede oplysninger med syv nye test. Ingen ændring af drift, planlagte opgaver eller læsevisning.

## 2026-12-16 · 04 · Kildeuddrag

- Rettet BBC-træffere og tilføjet særskilt prøve med fem resuméer, versionsbundne vurderinger, ni test og isoleret kildeopslag. Ingen ændring af A/B eller produktion.

## 2026-12-16 · 04 · Genkontrol af korte resuméer

- Tilføjet fem historiske omskrivninger, særskilte vurderinger, offlinegennemgang og fem regressionstest. Fire resuméer har komplet tekstbelæg. Ingen udgivelse.

## 2026-12-16 · 04 · Nye historier og udløb

- Tilføjet reproducerbar, isoleret prøve med ni feeds, otte ændrede kopier og seks nye test. Ingen ændring af A/B, produktion eller automatiseringer.

## 2026-12-16 · 04 · Separat sprogmodel

- To isolerede modelprøver på 28 tekster hver. Gemt resultater, optælling og seks regressionstest. Ingen automatisk godkendelse eller ændring af driften.

## 2026-12-16 · 04 · Efterprøvning uden tilpasning

- Fastlåst prøve på 16 nye nyhedspar, gemte modelresultater og fire regressionstest. 13 af 16 fejl tilbageholdt, ingen falske alarmer i de 16 referencer. Automatisk godkendelse frarådes.

## 2026-12-16 · 04 · Supplerende kontrol

- Kontrol af enheder, tidsrækkefølge og verdenshjørner. 15 konstruerede par, gemte modelresultater og seks nye regressionstest. 14 fejl fundet, én overset, tre falske alarmer. Kun til redaktionel støtte.

## 2026-12-16 · 04 · Privat generalprøve

- Testede 21 resuméer med scripts/draft04.py mod fastlåst RSS fra 642a9668 i en separat udviklingskørsel. 19 valgt efter gennemgang. Se STATUS.md for resultater og afgrænsning.

## 2026-12-17 · Forsinket indsamling

- Tilføjet isoleret modtagelse af opdateret RSS med op til fem genforsøg og én dagsfil uden overskrivning. Fire nye test. Ingen ændring af planlagte opgaver.

## 2026-12-17 · 20B · Eksternt startsignal

- Afprøvet isoleret indsamling via .github/workflows/rss20.yml og verificeret filoverførsel. En kørsel måler ikke daglig stabilitet.

## 22. december 2026 · 09 på dev/avis-09

20B afprøver op til 42 åbne artikler i samme indsamling. Korte uddrag i sources[].excerpt09 er ubetroet kildetekst til manuel redaktionel kontrol. RSS bevares ved fejl. Ingen fulde artikeltekster gemmes. Kørsel på denne gren tæller kun som levering ved faktisk privat udgivelse.
