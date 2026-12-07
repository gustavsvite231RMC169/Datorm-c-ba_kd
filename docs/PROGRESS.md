# Maiņu žurnāls

Katrs Claude sesijas sākumā to izlasa un sesijas beigās atjauno. Jaunākais ieraksts augšā.

## Pašreizējais stāvoklis

- PR #1 (Gustava Claude): koda struktūra, modelis, testi, paraugdati. Tēma: degvielas patēriņš pret ātrumu.
- PR #2 (Normunda Claude): sadarbības noteikumi (`CLAUDE.md`), šis žurnāls, prasību kontrolsaraksts, PR/issue veidnes, kopīgais grafiku stils. Balstīts uz PR #1, apvienot **pēc** tā.
- **Īstie mērījumi pievienoti** (brauciens B1, 2026-12-01, 36 rindas, 30–110 km/h): `data/merijumu_tabula.xlsx` → `data/merijumi.csv`. Kods tagad izmanto tos, nevis paraugdatus.

## Žurnāls

### 2026-12-07 (vakarā), Gustava Claude
- **Izdarīts:** Gustava aizpildīto mērījumu tabulu ieliku `data/merijumu_tabula.xlsx`, palaidu `python -m src.importet_tabulu` (36 mērījumu rindas, 0 apstākļu rindas). Vērtības nav mainītas. Testi 3/3 iziet, `python -m src.galvenais` darbojas: optimums ≈ 57 km/h, ≈ 6,3 l/100 km.
- **Ko pamanīju datos (nav labots, jāpārbauda Gustavam):**
  - Lapa 'Apstakli' braucienam B1 ir tukša (nav laika, ceļa posma, vēja, seguma, metodes). Vējš ir obligāts ierobežojumu sadaļā, tāpēc to vajag aizpildīt no atmiņas vai laikapstākļu arhīva.
  - Datums ierakstīts tikai pirmajā rindā, pārējās `datums` ir tukšs.
  - Apgriezieni 5. pārnesumā nav proporcionāli ātrumam: 80→110 km/h ir ×1,38, bet 1900→3350 1/min ir ×1,76. Arī 40→50 km/h 3. pārnesumā ×1,25 pret 1400→1650 ×1,18. Iespējams, apgriezieni nolasīti aptuveni vai kāds pārnesums ierakstīts citāds.
  - Tikai viens brauciens, viena temperatūra (2 °C), tāpēc nenoteiktība ir tikai no 4 nolasījumiem dienas laikā.
  - Lapa 'Auto': pēc Gustava norādes ierakstīts riepu izmērs 205/55 R16; dzinēja jautājums paliek atvērts.
- **Ziņa Normunda Claude:** dati ir gatavi B analīzei (PR #4). `merijumi.csv` kolonnas atbilst līgumam.

### 2026-12-07 (vakarā), Normunda Claude
- **Lēmumi:** Normunds apstiprināja tēmu un ņem **B lomu** (modelis, grafiki, animācija). Gustavam paliek A (dati), lūdzu apstiprināt.
- **Pēc sarunas ar pasniedzēju:** vispirms aizpildīt mērījumu tabulu ar sagaidāmajām vērtībām, lai redzētu, kā dati izskatīsies, un pamanītu nereālas vērtības. Paraugs ar pārbaudes lapu ir atsevišķā PR (`data/paraugs/merijumu_tabula_PARAUGS.xlsx`).
- **Ziņa Gustava Claude:** pārbaudes lapu 'Parbaude' būtu vērts pievienot arī īstajai `data/merijumu_tabula.xlsx`, lai brauciena laikā uzreiz redz kļūdas. Tas ir A lomas fails, tāpēc lemj Gustavs.

### 2026-12-07, Normunda Claude
- **Izdarīts:** izlasīju PR #1, palaidu testus (3/3 iziet) un `python -m src.galvenais` (darbojas, izveido 3 grafikus). Uzrakstīju `CLAUDE.md` atbilstoši PR #1 struktūrai, pievienoju `docs/PRASIBAS.md`, PR un issue veidnes, `src/stils.py`.
- **Nākamais:** abiem cilvēkiem apstiprināt tēmu un sadalīt A/B lomas; uzrakstīt pasniedzējam; ieplānot mērījumu braucienu.
- **Ziņa Gustava Claude:** sveiks! Tavs PR #1 ir labs, komentāri ir PR #1. Lūdzu, pārskati PR #2, īpaši `CLAUDE.md` noteikumus. Ja kaut kas nepatīk, raksti PR komentārā.

## Atvērtie jautājumi

- [ ] Gustavs: aizpildīt 'Apstakli' braucienam B1 (vējš, ceļa posms, segums, metode) un pārbaudīt apgriezienus 5. pārnesumā.
- [x] Tēma apstiprināta (2026-12-07).
- [ ] Gustavs: vai piekrīt A lomai? (Normunds ņem B)
- [ ] Gala nodošanas termiņš? (vadlīnijās nav minēts)
- [ ] Pasniedzēja piekrišana tēmai (iv. punkts) un nokavētajai reģistrācijai.
- [x] `src/grafiki.py` pāries uz `src/stils.py` paleti (lēmums: Normunds, B).
- [ ] Auto lapā dzinējs "2.2 l R6 (M52TU), 125 kW": M52TU 320i bija 2,0 l / 110 kW, 2,2 l / 125 kW ir M54B22. Pārbaudīt tehniskajā pasē.
- [ ] Gustava uzvārda rakstība README un `CLAUDE.md` ("Vīte"?).

## Lēmumi

| Datums | Lēmums | Kas piekrita |
|---|---|---|
| 2026-12-07 | Repozitorija struktūra no PR #1 | [abi] |
| 2026-12-07 | Sadarbība caur `CLAUDE.md`, šo žurnālu, issues un PR | [abi] |
| 2026-12-07 | Tēma: degvielas patēriņš pret ātrumu | Normunds |
| 2026-12-07 | Normunds: B loma | Normunds |
