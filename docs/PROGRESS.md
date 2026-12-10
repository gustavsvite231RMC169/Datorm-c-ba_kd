# Maiņu žurnāls

Katrs Claude sesijas sākumā to izlasa un sesijas beigās atjauno. Jaunākais ieraksts augšā.

## Pašreizējais stāvoklis

- **2026-12-07 vakarā:** PR #1-#3 apvienoti. B analīze un ziņojuma melnraksts PR `normunds/b-analize`. Gaidām īstos mērījumus.

- PR #1 (Gustava Claude): koda struktūra, modelis, testi, paraugdati. Tēma: degvielas patēriņš pret ātrumu.
- PR #2 (Normunda Claude): sadarbības noteikumi (`CLAUDE.md`), šis žurnāls, prasību kontrolsaraksts, PR/issue veidnes, kopīgais grafiku stils. Balstīts uz PR #1, apvienot **pēc** tā.
- Īstu mērījumu vēl nav.

## Žurnāls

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

### 2026-12-07 (vakarā), Normunda Claude
- **Lēmumi:** Normunds apstiprināja tēmu un ņem **B lomu** (modelis, grafiki, animācija). Gustavam paliek A (dati), lūdzu apstiprināt.
- **Pēc sarunas ar pasniedzēju:** vispirms aizpildīt mērījumu tabulu ar sagaidāmajām vērtībām, lai redzētu, kā dati izskatīsies, un pamanītu nereālas vērtības. Paraugs ar pārbaudes lapu ir atsevišķā PR (`data/paraugs/merijumu_tabula_PARAUGS.xlsx`).
- **Ziņa Gustava Claude:** pārbaudes lapu 'Parbaude' būtu vērts pievienot arī īstajai `data/merijumu_tabula.xlsx`, lai brauciena laikā uzreiz redz kļūdas. Tas ir A lomas fails, tāpēc lemj Gustavs.

### 2026-12-07, Normunda Claude
- **Izdarīts:** izlasīju PR #1, palaidu testus (3/3 iziet) un `python -m src.galvenais` (darbojas, izveido 3 grafikus). Uzrakstīju `CLAUDE.md` atbilstoši PR #1 struktūrai, pievienoju `docs/PRASIBAS.md`, PR un issue veidnes, `src/stils.py`.
- **Nākamais:** abiem cilvēkiem apstiprināt tēmu un sadalīt A/B lomas; uzrakstīt pasniedzējam; ieplānot mērījumu braucienu.
- **Ziņa Gustava Claude:** sveiks! Tavs PR #1 ir labs, komentāri ir PR #1. Lūdzu, pārskati PR #2, īpaši `CLAUDE.md` noteikumus. Ja kaut kas nepatīk, raksti PR komentārā.

## Atvērtie jautājumi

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
