# Ko darīt pēc mērījumu brauciena

Viss ceļš no aizpildītas tabulas līdz ziņojumam. Komandas palaiž no repozitorija saknes.

## 1. Dati repozitorijā (5 min)

1. Brauciena laikā aizpildītā Excel tabula jāsaglabā kā `data/merijumu_tabula.xlsx`.
   Lapā **Apstakli** aizpildi datumu, laiku, posmu, temperatūru, vēju, pasažierus, apsildi un metodi.
2. Pārvērš uz CSV:
   ```bash
   python -m src.importet_tabulu
   ```
3. **Nekādā gadījumā** neizmanto `data/paraugs/` failus kā īstus datus.

## 2. Datu pārbaude (10 min)

```bash
python -m src.parbaude
```

Programma izdrukā aizdomīgās rindas. Katrai izlem:

| Situācija | Ko darīt |
|---|---|
| Pārrakstīšanās kļūda (aizmirsts komats, sajaukti cipari) | Izlabo Excel tabulā, piezīmēs ieraksti "Izlabots: 58 → 5,8" |
| Mērījums nav labojams (nav atiestatīts rādītājs, sastrēgums, bremzēšana) | Piezīmēs ieraksti **`IZSLĒGT: iemesls`**. Rinda paliek datos, bet analīzē netiek izmantota |
| Atkārtojumi atšķiras, bet abi izskatās ticami | Neko nedzēs. Ja iespējams, pārmēri šo ātrumu |
| Apgriezieni neatbilst pārnesumam | Pārbaudi, kurš no abiem ierakstīts nepareizi, un izlabo |

Pēc labojumiem atkārto 1.2 un 2. soli, līdz pārbaude saka "Aizdomīgu rindu nav".

## 3. Analīze (1 min)

```bash
python -m src.galvenais
python -m src.simulators --ekranuznemums   # simulatora attēls ziņojumam (vajag pygame)
python -m src.galvenais                    # vēlreiz, lai attēls nonāk report/atteli/
```

Tas izdara visu: pielāgo modeli, aprēķina optimālo ātrumu un praktiski vienāda patēriņa diapazonu,
patēriņa sadalījumu, izmaksas, parametru ietekmi, rokas pārbaudi, vēju, saglabā 6 grafikus
un animāciju, un uzraksta visus skaitļus ziņojumam (`report/generets/`).

**Pārbaudi izdrukā:**
- nav brīdinājuma par PARAUGDATIEM;
- R² pielāgotajam modelim ir tuvu 1, RMSE ir mazāks par ~0,2 l/100 km;
- optimālais ātrums ir saprātīgā robežā (40-80 km/h), un analītiskā un skaitliskā vērtība sakrīt;
- rokas aprēķins sakrīt ar Python vērtību.

Notebook `code/analize.ipynb` parāda tos pašus soļus pa vienam ar paskaidrojumiem.

## 4. Ziņojums (1-2 h)

1. Kompilē `report/zinojums.tex` ar **XeLaTeX** (Overleaf: augšupielādē visu `report/` mapi kā zip,
   Menu → Compiler → XeLaTeX). Visi skaitļi, tabulas un attēli jau būs aktuāli.
2. Atrodi visas **sarkanās** vietas `[...]` un aizpildi tās:
   - posms, datums, apstākļi (2.2. nodaļa);
   - ko darījāt ar aizdomīgajām rindām (4.5.);
   - salīdzinājums ar laika ziņu vēju (5.1.);
   - vai efektīvie $C_dA$, $C_{rr}$, $P_0$ ir ticami (5.2.);
   - **Diskusija** (7.): tas ir vienīgais lielākais teksts, kas jāuzraksta pašiem;
   - pasniedzēja vārds titullapā.
3. Pārliecinies, ka titullapā **nav** sarkanā brīdinājuma par paraugdatiem.

## 5. Nodošana

1. Commit uz jaunu zaru, piemēram `normunds/merijumi`, un PR (dati, rezultāti, ziņojums).
2. README: aizpildi sadaļu "Rezultātu un secinājumu kopsavilkums" un katra ieguldījumu.
3. Pārej cauri `docs/PRASIBAS.md` un atzīmē izpildīto.
4. Gala PDF saglabā kā `report/zinojums.pdf`.
