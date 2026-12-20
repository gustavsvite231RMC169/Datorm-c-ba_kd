# Auto degvielas patēriņš atkarībā no ātruma

Kursa darbs BM0175 „Datormācība”: *Python izmantošana inženiertehnisku uzdevumu analīzei, simulācijai un vizualizācijai.*

## Projekta apraksts un mērķis

Pētāmais jautājums: kā degvielas patēriņš (l/100 km) ir atkarīgs no braukšanas ātruma, kurš ātrums ir visekonomiskākais un cik vairāk maksā ātrāka braukšana salīdzinājumā ar ietaupīto laiku?

Teorija īsumā:

- gaisa pretestība F_a = ½·ρ·C_d·A·v², rites pretestība F_r = C_rr·m·g;
- patēriņš Q(v) = (F_a + F_r)/(η·E) + P₀/(v·E), kur E ≈ 32 MJ/l (benzīns) vai ≈ 36 MJ/l (dīzelis);
- tātad Q(v) = a/v + b + c·v², U formas līkne ar minimumu pie mērena ātruma.

## Autori

| Vārds, uzvārds | Apliecības nr. | GitHub |
|---|---|---|
| Normunds Lucijanovs | 231RMC166 | LucijanovsNormunds231RMC166 |
| Gustavs Vīte | 231RMC169 | gustavsvite231RMC169 |

## Katra dalībnieka ieguldījums

- **Gustavs Vīte:** mērījumu plāns un tabula, mērījumu dati un to importēšana (`dati.py`, `importet_tabulu.py`), datu apstrāde un nenoteiktības, auto parametri.
- **Normunds Lucijanovs:** fizikālais modelis un pielāgošana (`modelis.py`, `analize.py`), izmaksu kalkulators, grafiki, animācija un Pygame simulators (`grafiki.py`, `animacija.py`, `simulators.py`).
- **Kopā:** mērījumu brauciens, datu pārbaude (`parbaude.py`), `galvenais.py`, notebook, ziņojums un README.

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
│   ├── analize.py              patēriņa sadalījums, parametru ietekme, teorijas nobīde, pārbaudes aprēķins, vējš
│   ├── simulators.py           interaktīvs Pygame simulators (python -m src.simulators)
│   ├── grafiki.py              grafiki → results/plots/ (PNG un PDF)
│   ├── animacija.py            divu auto animācija → results/animations/
│   ├── stils.py                grafiku stils un krāsas
│   ├── eksports.py             rezultāti → results/rezultati.json un report/generets/ (LaTeX)
│   ├── galvenais.py            palaiž visu analīzi
│   └── importet_tabulu.py      Excel tabula → CSV faili
├── data/
│   ├── merijumu_tabula.xlsx    oriģinālā mērījumu tabula (Excel)
│   ├── merijumi.csv            mērījumi (viena rinda = viens brauciens vienā virzienā)
│   ├── apstakli.csv            brauciena apstākļi (laikapstākļi, pasažieri, metode)
│   └── auto_parametri.csv      auto dati un pieņēmumi (masa, C_d, A, C_rr, η, P₀, cena)
├── assets/bmw_e46.png          auto attēls animācijai un simulatoram
├── results/
│   ├── plots/                  grafiki (PNG un PDF)
│   ├── animations/             animācija (GIF)
│   └── rezultati.json          galvenie skaitliskie rezultāti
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

Mērījumi pierakstīti `data/merijumu_tabula.xlsx` (ātrumi 30–110 km/h, abi virzieni, 2 atkārtojumi). `python -m src.importet_tabulu` no tās izveido `merijumi.csv`, `apstakli.csv` un `auto_parametri.csv`.

Auto: BMW E46 320i (2000, M54B22). Parametri `auto_parametri.csv` ir novērtējumi no literatūras.

## Nepieciešamā programmatūra

Python 3.9 vai jaunāks. Bibliotēkas: NumPy, SciPy, pandas, openpyxl, Matplotlib, Pygame, Jupyter, pytest.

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

Ziņojumu kompilē ar XeLaTeX: `cd report && latexmk -xelatex zinojums.tex` (vai Overleaf ar XeLaTeX).

## Rezultātu un secinājumu kopsavilkums

- **Modelis** Q(v) = a/v + b + c·v² labi apraksta mērījumus: R² = 0,98, vidējā novirze 0,09 l/100 km.
- **Visekonomiskākais ātrums** ir ap 57 km/h (6,3 l/100 km), bet minimums ir lēzens: no 48 līdz 67 km/h patēriņš atšķiras mazāk par 0,1 l/100 km (brauciena datora izšķirtspēja).
- **Teorija pret mērījumiem:** teorētiskais modelis ar literatūras parametriem patēriņu novērtē par zemu par 17–43 % (vidēji 29 %), visvairāk mazos ātrumos.
- **Kur aiziet degviela:** pie 50 km/h gaisa pretestībai tikai 14 %, pie 90 km/h jau 41 %.
- **Izmaksas:** maršrutā Rīga–Liepāja (220 km) 90 nevis 80 km/h ietaupa 18 min un maksā par 1,56 EUR vairāk, t.i., ~5 EUR par ietaupīto stundu.
- **Parametru ietekme:** masa un rites pretestība palielina patēriņu, bet nemaina optimālo ātrumu; pretvējš 5 m/s pie 90 km/h palielina patēriņu par ~18 %.

Sīkāk: `report/zinojums.pdf`.
