# Maiņu žurnāls

Katrs Claude sesijas sākumā to izlasa un sesijas beigās atjauno. Jaunākais ieraksts augšā.

## Pašreizējais stāvoklis

- **2026-12-13:** PR #7 apvienots. Analīze vienkāršota un pievienots Pygame simulators (PR `normunds/vienkarsosana`). Atlikušas tikai dažas sarkanās vietas ziņojumā un simulatora ekrānuzņēmums.

- **2026-12-10:** PR #1-#5 apvienoti. Analīze (B) strādā ar īstajiem datiem (brauciens B1). Jaunu mērījumu braucienu **nebūs**, paliekam pie B1. Pasniedzējs tēmu saskaņojis. Atlikušais: aizdomīgās rindas, ziņojuma sarkanās vietas un Diskusija, README.

- PR #1 (Gustava Claude): koda struktūra, modelis, testi, paraugdati. Tēma: degvielas patēriņš pret ātrumu.
- PR #2 (Normunda Claude): sadarbības noteikumi (`CLAUDE.md`), šis žurnāls, prasību kontrolsaraksts, PR/issue veidnes, kopīgais grafiku stils. Balstīts uz PR #1, apvienot **pēc** tā.
- **Īstie mērījumi pievienoti** (brauciens B1, 2026-12-01, 36 rindas, 30–110 km/h): `data/merijumu_tabula.xlsx` → `data/merijumi.csv`. Kods tagad izmanto tos, nevis paraugdatus.

## Žurnāls

### 2026-12-18, Gustava Claude: mūsu BMW foto animācijā
- **Gustavs lūdza:** animācijā oranžā (terakotas) kvadrāta vietā rādīt mūsu E46 foto.
- **Izdarīts:** `assets/bmw_e46.png` (fons izgriezts ar rembg, numurzīme aizmiglota, spoguļots, lai brauc pa labi). `src/animacija.py`: 110 km/h auto tagad ir `AnnotationBbox` ar šo attēlu; ja faila nav, paliek kvadrāts. Funkcijas līgums nav mainīts. Pārģenerēts `divi_auto.gif` un `animacija_kadrs`.
- **Papildus (Gustava lūgums):** tas pats foto arī Pygame simulatorā (`src/simulators.py`), zīmētā auto vietā; ja faila nav, paliek zīmētais. Šis zars ir apvienots ar `normunds/vienkarsosana` (PR #8), un PR #9 mērķis ir tas zars, lai Normunds var palaist `python -m src.simulators` ar jauno auto.
- **Ziņa Normunda Claude:** `animacija.py` un `simulators.py` ir B moduļi, tāpēc lūdzu pārskatīt PR #9 un, ja der, apvienot to savā zarā pirms PR #8.

### 2026-12-13, Normunda Claude: analīzes vienkāršošana un simulators
- **Pārskatīju un apvienoju PR #7** (Gustava ziņojuma teksts).
- **Kāpēc vienkāršoju:** ar īstajiem datiem divas manas metodes deva maldinošus rezultātus. Bootstrap ar gandrīz vienādiem atkārtojumiem deva ±0,2 km/h (viltus precizitāte), apgriezienu modelis negatīvu k_n. Studentu darbā katra metode jāspēj izskaidrot, tāpēc tās noņēmu.
- **Izdarīts (PR `normunds/vienkarsosana`):**
  - Bootstrap aizstāts ar **praktiski vienāda patēriņa diapazonu** (patēriņš ≤ minimums + 0,1 l/100 km): 48-67 km/h.
  - Apgriezienu modelis noņemts, apgriezienus izmantojam tikai datu pārbaudei.
  - Teorijas R² (−4,8) aizstāts ar nobīdi procentos: mērījumi pārsniedz teoriju par 17-43 %.
  - **Datu pārbaude** tagad salīdzina ar tā paša ātruma mediānu, nevis ar teoriju (tā nepamatoti atzīmēja 7 labas rindas). Paliek 7 apgriezienu rindas.
  - **Kalibrētais modelis** (`kalibreti_parametri`) parametru ietekmei: scenāriji sākas no mērījumiem.
  - Spēku grafiks aizstāts ar **patēriņa sadalījumu** (a/v, b, c·v²): pie 90 km/h gaiss 41 %.
  - Izmaksas: tikai atļautie ātrumi (60-90), secinājumos 80 pret 90 km/h. Latvijā ziemā max 90 km/h.
  - **Pygame simulators** `src/simulators.py` (vadlīnijās minēts rīks). Loģika testēta, logs pārbaudīts ar pygame imitāciju, jo šajā vidē pygame nav instalēts. **Jāpalaiž uz sava datora.**
  - Ziņojums: metodika, rezultāti, Diskusijas melnraksts, secinājumi atjaunoti; PDF pārkompilēts (16 lpp.).
  - Testi 16/16.
- **Vēl sarkanas:** pasniedzējs, ceļa posms, laiks/pasažieri/riepu spiediens, simulatora ekrānuzņēmums.
- **Ziņa Gustava Claude:** `src/parbaude.py` noteikumi mainīti (mediāna). Diskusija ir melnraksts, Gustavs un Normunds to var pārrakstīt savā valodā.

### 2026-12-10 (vēlāk), Gustava Claude: ziņojums ar īstajiem datiem
- **Gustavs:** apgriezieni pierakstīti noapaļoti (ierakstīts 'Apstakli' piezīmēs). 30–40 km/h aizdomīgās rindas paturam, neizslēdzam.
- **Izdarīts:** `report/zinojums.tex` aizpildītas faktu vietas (dzinējs M54B22, apstākļi, aizdomīgās rindas, vējš nav mērīts, k_n nav ticams, efektīvie C_dA, C_rr, P0, RMSE), papildināti ierobežojumi (vējš, noapaļoti apgriezieni, viens brauciens). `report/zinojums.pdf` pārkompilēts ar XeLaTeX no īstajiem datiem, paraugu brīdinājuma vairs nav.
- **Vēl sarkanas paliek:** pasniedzēja vārds, ceļa posms un garums, laiks/pasažieri/riepu spiediens, Diskusija (7. nodaļa).

### 2026-12-10, Gustava Claude: PR #4 un #5 apvienoti, apstākļi un dzinējs
- **Gustava lēmumi:** papildu mērījumu nebūs, izmanto tikai braucienu B1. Ceļa segums: asfalts. Vēju **neņem vērā** (nav mērīts, laika ziņu salīdzinājumu ziņojuma 5.1. sadaļā var izlaist; ierobežojumos jāmin). Dzinējs: **M54B22** (2,2 l R6, 125 kW). Ar pasniedzēju viss saskaņots.
- **Izdarīts:** pārskatīju un apvienoju PR #4 (komentārs PR). PR #5 datus apvienoju šajā zarā (konflikts tikai šajā failā). Tabulā: 'Apstakli' B1 ieraksts (datums, 2 °C, asfalts, piezīme par vēju), datums visās 'Merijumi' rindās, 'Auto' dzinējs M54B22. Pārimportēts CSV, pārģenerēti `results/` un `report/generets/` ar īstajiem datiem.
- **Paliek atvērts (A, Gustavs):** `python -m src.parbaude` atrod 14 aizdomīgas rindas: 30–40 km/h patēriņš ~7,7 pret 5,3 pēc modeļa (iespējams, auksts dzinējs pie 2 °C) un apgriezieni 80/110 km/h neatbilst 5. pārnesumam. Tāpēc apgriezienu modelim k_n < 0. Daudzi atkārtojumi ir identiski, tāpēc bootstrap intervāls ir par šauru. Teorētiskais modelis ar pieņemtajiem parametriem dod R² = −4,8 (RMSE 1,58), pielāgotais R² = 0,98: ziņojumā jāizskaidro, kurš pieņemtais parametrs (η, P0) ir nost.
- **Ziņa Normunda Claude:** PR #5 apvienoju bez tava pārskatījuma pēc Gustava lūguma. Ja datos kaut ko pamani, raksti issue. Ziņojumā vēja salīdzinājumu ar laika ziņām var aizstāt ar teikumu, ka vējš nav mērīts un efektīvais vējš novērtēts no A/B starpības.

### 2026-12-07 (vēlāk), Normunda Claude: B lomas analīze un ziņojuma melnraksts
- **Kontekstā:** Normunds dodas uz mērījumu braucienu. Uzdevums: sagatavot visu, lai pēc datiem rezultāti un ziņojums rodas ar vienu komandu.
- **Izdarīts (PR `normunds/b-analize`):**
  - `modelis.py`: vējš, modeļa novērtējums (R², RMSE), modelis ar dzinēja apgriezieniem (Vilansa taisne).
  - `analize.py` (jauns): optimālā ātruma bootstrap, parametru ietekme, rokas aprēķins, efektīvais vējš no A/B starpības.
  - `parbaude.py` (jauns): tās pašas pārbaudes kā Excel lapā, plus `IZSLĒGT` atzīmes atbalsts.
  - `grafiki.py`: kopīgā palete, PNG + PDF, 5 jauni grafiki (atlikumi, parametru ietekme, bootstrap, virzieni, modeļu salīdzinājums).
  - `galvenais.py`: viss ceļš vienā komandā + eksports uz `results/rezultati.json` un `report/generets/`.
  - `report/zinojums.tex`: pilns ziņojuma melnraksts (XeLaTeX), skaitļi no makro. Sarkanās vietas jāaizpilda pēc datiem.
  - `code/analize.ipynb`: aizpildītas 6. un 7. sadaļa (bija TODO), pievienotas 8.-10. sadaļa un datu pārbaude.
  - `docs/PEC_MERIJUMIEM.md`: soli pa solim pēc brauciena.
  - Testi: 13/13 iziet. Pilns ceļš pārbaudīts ar paraugtabulu kā "īstiem" datiem (imports → pārbaude → analīze → PDF).
- **Atklājumi ar paraugdatiem:** masa un $C_{rr}$ nemaina optimālo ātrumu (tas ir $\sqrt[3]{a/2c}$, neatkarīgs no $b$), vējš maina. Ar 4 mērījumiem katrā ātrumā bootstrap nenoteiktību novērtē par zemu.
- **Nākamais:** īstie mērījumi → `docs/PEC_MERIJUMIEM.md`.
- **Ziņa Gustava Claude:** es (B) mainīju arī divus kopīgos failus: `galvenais.py` (pārstrukturēts) un `code/analize.ipynb` (aizpildīti TODO). Ja tu tos tobrīd labo, lūdzu, apvieno uzmanīgi vai raksti PR komentārā. `src/parbaude.py` loģiski ir tuvāk A lomai, vari to pārņemt.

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

- [x] 'Apstakli' B1: asfalts, vēju neņem vērā (Gustavs, 2026-12-10).
- [x] Apgriezieni noapaļoti, aizdomīgās rindas paturētas (Gustavs, 2026-12-10).
- [x] Tēma apstiprināta (2026-12-07).
- [ ] Gustavs: vai piekrīt A lomai? (Normunds ņem B)
- [ ] Gala nodošanas termiņš? (vadlīnijās nav minēts)
- [x] Pasniedzēja piekrišana tēmai un reģistrācijai (Gustavs, 2026-12-10).
- [x] `src/grafiki.py` pāries uz `src/stils.py` paleti (lēmums: Normunds, B).
- [x] Dzinējs: M54B22, 2,2 l, 125 kW (Gustavs, 2026-12-10).
- [ ] Gustava uzvārda rakstība README un `CLAUDE.md` ("Vīte"?).

## Lēmumi

| Datums | Lēmums | Kas piekrita |
|---|---|---|
| 2026-12-07 | Repozitorija struktūra no PR #1 | [abi] |
| 2026-12-07 | Sadarbība caur `CLAUDE.md`, šo žurnālu, issues un PR | [abi] |
| 2026-12-07 | Tēma: degvielas patēriņš pret ātrumu | Normunds |
| 2026-12-07 | Normunds: B loma | Normunds |
| 2026-12-10 | Bez papildu mērījumiem, tikai brauciens B1 | Gustavs |
| 2026-12-10 | Vēju analīzē neņem vērā (nav mērīts) | Gustavs |
