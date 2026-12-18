# Auto degvielas patēriņš atkarībā no ātruma

Kursa darbs BM0175 „Datormācība”: *Python izmantošana inženiertehnisku uzdevumu analīzei, simulācijai un vizualizācijai.*

> ⚠ Sadaļas ar **TODO** vēl jāaizpilda. Tēma atbilst vadlīniju 3. sadaļas iv. punktam, tāpēc tā jāsaskaņo ar pasniedzēju.

## Projekta apraksts un mērķis

Pētāmais jautājums: kā degvielas patēriņš (l/100 km) ir atkarīgs no braukšanas ātruma, kurš ātrums ir visekonomiskākais un cik vairāk maksā ātrāka braukšana salīdzinājumā ar ietaupīto laiku?

Teorija īsumā:

- gaisa pretestība F_a = ½·ρ·C_d·A·v², rites pretestība F_r = C_rr·m·g;
- patēriņš Q(v) = (F_a + F_r)/(η·E) + P₀/(v·E), kur E ≈ 32 MJ/l (benzīns) vai ≈ 36 MJ/l (dīzelis);
- tātad Q(v) = a/v + b + c·v², U formas līkne ar minimumu pie mērena ātruma.

## Autori

| Vārds, uzvārds | Apliecības nr. | GitHub |
|---|---|---|
| TODO | TODO | @TODO |
| TODO | TODO | @TODO |

## Katra dalībnieka ieguldījums

- **TODO (A):** mērījumu plāns, OBD/brauciena datora dati, datu apstrāde un nenoteiktības.
- **TODO (B):** fizikālais modelis, pielāgošana, izmaksu kalkulators, grafiki un animācija.
- **Kopā:** mērījumu brauciens, ziņojums, README.

## Failu un mapju apraksts

```
├── README.md
├── requirements.txt            nepieciešamās bibliotēkas
├── report/
│   ├── zinojums.tex            ziņojums (XeLaTeX), skaitļi no generets/, attēli no atteli/
│   └── zinojums.pdf            kompilētais ziņojums
├── code/analize.ipynb          analīzes notebook soli pa solim
├── src/
│   ├── dati.py                 CSV nolasīšana, vidējās vērtības un nenoteiktības
│   ├── parbaude.py             aizdomīgu mērījumu atrašana, IZSLĒGT atzīmes
│   ├── modelis.py              fizikālais modelis, curve_fit, optimālais ātrums, izmaksas, vējš, kalibrētais modelis
│   ├── analize.py              patēriņa sadalījums, parametru ietekme, teorijas nobīde, rokas aprēķins, vējš
│   ├── simulators.py           interaktīvs Pygame simulators (python -m src.simulators)
│   ├── grafiki.py              grafiki → results/plots/ (PNG un PDF)
│   ├── animacija.py            divu auto animācija → results/animations/
│   ├── stils.py                kopīgais grafiku stils un krāsas
│   ├── eksports.py             rezultāti → results/rezultati.json un report/generets/ (LaTeX)
│   ├── galvenais.py            palaiž visu analīzi
│   └── importet_tabulu.py      Excel tabula → CSV faili
├── data/
│   ├── merijumu_tabula.xlsx    aizpildāmā mērījumu tabula (Excel, drukājama)
│   ├── merijumi.csv            mērījumi (viena rinda = viens brauciens vienā virzienā)
│   ├── apstakli.csv            brauciena apstākļi (laikapstākļi, pasažieri, metode)
│   ├── auto_parametri.csv      auto dati un pieņēmumi (masa, C_d, A, C_rr, η, P₀, cena)
│   └── paraugs/                SINTĒTISKI paraugdati koda pārbaudei
├── results/
│   ├── plots/
│   └── animations/
├── docs/                       darba žurnāls, prasību saraksts, instrukcija pēc mērījumiem
└── tests/                      automātiskie testi (python -m pytest)
```

### Datu formāts

`data/merijumi.csv` kolonnas:

| Kolonna | Nozīme |
|---|---|
| `brauciens_id` | brauciena apzīmējums, saista ar `apstakli.csv` |
| `datums` | GGGG-MM-DD |
| `atrums_kmh` | kruīza kontroles ātrums, km/h |
| `virziens` | `A` vai `B` (turp/atpakaļ pa to pašu posmu) |
| `distance_km` | nobrauktais posms, km |
| `paterins_l100km` | vidējais patēriņš posmā, l/100 km |
| `apgr_min` | dzinēja apgriezieni, 1/min |
| `parnesums` | pārnesums |
| `temperatura_C` | gaisa temperatūra, °C |
| `piezimes` | brīvs teksts |

Mērījumus ērtāk pierakstīt `data/merijumu_tabula.xlsx` (ātrumi 30–110 km/h, abi virzieni, 2 atkārtojumi jau ierakstīti). Pēc braucieniem `python -m src.importet_tabulu` no tās izveido `merijumi.csv`, `apstakli.csv` un `auto_parametri.csv`.

Auto: BMW E46 320i (2000). Parametri `auto_parametri.csv` ir novērtējumi no literatūras, tie jāprecizē.

Kamēr `data/merijumi.csv` ir tukšs, kods izmanto `data/paraugs/merijumi_paraugs.csv` un brīdina par to. Paraugdati ir ģenerēti no modeļa, tos nedrīkst izmantot ziņojumā.

## Nepieciešamā programmatūra

Python 3.10 vai jaunāks. Bibliotēkas: NumPy, SciPy, pandas, openpyxl, Matplotlib, Jupyter, pytest.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Kā palaist

No repozitorija saknes:

```bash
python -m src.importet_tabulu  # Excel tabula → data/*.csv
python -m src.parbaude         # aizdomīgu mērījumu pārbaude
python -m src.galvenais        # visa analīze, grafiki, animācija, skaitļi ziņojumam
python -m src.simulators       # interaktīvs simulators (bultiņas maina ātrumu)
jupyter notebook code/analize.ipynb
python -m pytest               # pārbaudes
```

Pēc mērījumiem soli pa solim: [`docs/PEC_MERIJUMIEM.md`](docs/PEC_MERIJUMIEM.md).

Ziņojumu kompilē ar XeLaTeX: `cd report && latexmk -xelatex zinojums.tex` (vai Overleaf ar XeLaTeX).

## Rezultātu un secinājumu kopsavilkums

TODO: optimālais ātrums, patēriņš un izmaksas pie dažādiem ātrumiem, modeļa un mērījumu sakritība, galvenie secinājumi.
