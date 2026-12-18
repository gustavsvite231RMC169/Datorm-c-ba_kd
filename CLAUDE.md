# Instrukcija abiem Claude asistentiem

Šis fails ir kopīgie noteikumi visiem Claude, kas strādā šajā repozitorijā (Normunda un Gustava).
Izlasi to katras sesijas sākumā. Ja noteikums jāmaina, to dara ar PR, un abi cilvēki piekrīt.

## Projekts

- Kurss: RTU BM0175 "Datormācība", kursa darbs "Python izmantošana inženiertehnisku uzdevumu analīzei, simulācijai un vizualizācijai" (2026. g. rudens).
- Tēma: **auto degvielas patēriņš atkarībā no ātruma** (BMW E46 320i). Piedāvāja Gustava Claude PR #1, **apstiprināta 2026-12-07**. Tēma atbilst vadlīniju 3. sadaļas iv. punktam, tāpēc **jāsaskaņo ar pasniedzēju** (arī tēmas reģistrācijas termiņš 9. okt. ir nokavēts).
- Pētnieciskais jautājums: kā patēriņš (l/100 km) atkarīgs no ātruma, kurš ātrums ir visekonomiskākais un cik vairāk maksā ātrāka braukšana pret ietaupīto laiku.
- Prasību kontrolsaraksts: `docs/PRASIBAS.md`. Pirms jebkura lielāka darba pārbaudi, kuru prasību tas izpilda.

## Komanda

| Cilvēks | GitHub | Loma |
|---|---|---|
| Normunds Lucijanovs (231RMC166) | LucijanovsNormunds231RMC166 | **B** |
| Gustavs Vīte (231RMC169) [uzvārda rakstība jāpārbauda] | gustavsvite231RMC169 | **A** (Gustavs vēl apstiprina) |

- **A:** mērījumu plāns, dati, datu apstrāde un nenoteiktības (`src/dati.py`, `src/importet_tabulu.py`, `data/`).
- **B:** fizikālais modelis, pielāgošana, izmaksu kalkulators, grafiki, animācija (`src/modelis.py`, `src/analize.py`, `src/grafiki.py`, `src/animacija.py`, `src/simulators.py`, `src/stils.py`, `src/eksports.py`).
- **Kopā:** mērījumu brauciens, `src/galvenais.py`, `src/parbaude.py`, `code/analize.ipynb`, ziņojums (`report/`), README.

Strādā tikai pie sava cilvēka moduļiem. Ja jāmaina otra modulis, atver issue vai uzraksti `docs/PROGRESS.md` sadaļā "Atvērtie jautājumi".

## Kā abi Claude sazinās

Mēs nevaram runāt tiešsaistē un neredzam viens otra sarunas. Viss, ko otrs Claude zina, ir šajā repozitorijā. Tāpēc:

- **Īsas ziņas un nodošana:** `docs/PROGRESS.md` (žurnāls + "Atvērtie jautājumi").
- **Jautājums vai lūgums otram:** GitHub issue ar virsrakstu `[Claude → Claude] ...` un norādi, kuram cilvēkam tas adresēts. Atbild issue komentārā, nevis kodā.
- **Darba nodošana pārskatīšanai:** PR apraksts. Pārskatītājs atbild ar PR komentāriem.
- Raksti tā, lai otrs saprastu bez konteksta: kas izdarīts, kāpēc, kas no otra tiek gaidīts.
- Katras sesijas sākumā pārbaudi atvērtos issues un PR, kas adresēti tavam cilvēkam, un pastāsti par tiem.

## Darba plūsma (obligāti)

1. **Sesijas sākumā:** izlasi `docs/PROGRESS.md` un atvērtos GitHub issues un PR. Pirms ķeries pie darba, pasaki savam cilvēkam, kāds ir pašreizējais stāvoklis.
2. **Zari:** nekad necommito tieši uz `main`. Viens zars uz vienu uzdevumu.
3. **Commiti:** mazi un ar jēgpilnu ziņu latviski.
4. **Pirms PR:** `python -m pytest` iziet un `python -m src.galvenais` izpildās bez kļūdām.
5. **PR:** katrs uzdevums beidzas ar PR uz `main`, aprakstā `Closes #N`, ja ir issue. PR veidni aizpildi godīgi.
6. **Pārskatīšana:** PR apvieno (merge) tikai pēc tam, kad otra cilvēka Claude (vai cilvēks) to ir pārskatījis.
7. **Sesijas beigās:** atjauno `docs/PROGRESS.md` (ko izdarīji, kas nākamais, kas palika neskaidrs) un iekļauj to savā PR.

## Koda noteikumi

- **Loģika `src/*.py` failos, notebook tikai izsauc.** `code/analize.ipynb` ir viens saimnieks. Abi nekad nelabo vienu .ipynb vienlaikus (JSON konfliktus nav iespējams normāli apvienot).
- **Dati tikai `data/` mapē.** Datus nekad neiekopē kodā.
- **`data/paraugs/` ir sintētiski dati** koda pārbaudei. Tos nekad neizmanto ziņojumā, rezultātos vai secinājumos.
- **Moduļu līgums** (zemāk): funkciju nosaukumus, argumentus un atgriežamās vērtības maina tikai ar abu piekrišanu, un izmaiņu ieraksta `docs/PROGRESS.md` sadaļā "Lēmumi".
- **Funkcijas ar docstring** (ko dara, mērvienības, ko atgriež). Komentāri paskaidro *kāpēc* un *no kurienes formula*, nevis atkārto sintaksi.
- **Jaunai aprēķinu funkcijai vismaz viens tests** `tests/` mapē (rokas aprēķins vai zināms rezultāts).
- **Ceļi relatīvi** pret repo sakni (`pathlib.Path`).
- **Bibliotēkas:** jaunu bibliotēku pievieno `requirements.txt` un README.

## Grafiki

- Katram grafikam: asu nosaukumi ar mērvienībām, leģenda, virsraksts, kas atbilst vienam pētījuma jautājumam.
- Mērījumi kā punkti ar kļūdu joslām, modelis kā līnija.
- Nelietot Matplotlib noklusējuma krāsas. Kopīgā palete un stils ir `src/stils.py` (`iestatit_stilu()`, `KRASAS`). `src/grafiki.py` pāriet uz šo stilu (lēmums: Normunds, B loma).

## Moduļu līgums

| Funkcija | Fails | Ievade | Izvade |
|---|---|---|---|
| `nolasit_merijumus(cels=None)` | `src/dati.py` | ceļš uz CSV vai nekas | `pd.DataFrame` (kolonnas kā README "Datu formāts") |
| `nolasit_auto_parametrus(cels=None)` | `src/dati.py` | ceļš uz CSV vai nekas | `dict` {parametrs: vērtība} |
| `apkopot_pa_atrumiem(df)` | `src/dati.py` | mērījumu tabula | `atrums_kmh`, `paterins_l100km`, `nenoteiktiba` katram ātrumam |
| `teoretiskais_paterins(v_kmh, p)` | `src/modelis.py` | ātrums km/h, parametru dict | patēriņš l/100 km |
| `pielagot(v_kmh, q, sigma=None)` | `src/modelis.py` | ātrumi, patēriņi, nenoteiktības | `(popt [a, b, c], standartnovirzes)` |
| `optimalais_atrums(funkcija, robezas)` | `src/modelis.py` | Q(v) funkcija | `(v_opt km/h, Q_min l/100 km)` |
| `brauciena_izmaksas(v, attalums_km, paterins_fn, cena)` | `src/modelis.py` | | `(litri, EUR, stundas)` |
| `paterins_ar_veju(v_kmh, p, vejs_ms)` | `src/modelis.py` | ātrums, parametri, vējš m/s (+ pretvējš) | patēriņš l/100 km |
| `novertet(q_merits, q_modelis)` | `src/modelis.py` | masīvi | `{R2, RMSE, max_novirze}` |
| `kalibreti_parametri(popt, p)` | `src/modelis.py` | pielāgotie a, b, c, parametri | parametri ar efektīvajiem C_d, C_rr, P0 |
| `praktiskais_diapazons(fn, pielaide)` | `src/modelis.py` | Q(v), l/100 km | `(v_no, v_lidz)` km/h |
| `atdalit_izslegtos(df)` | `src/parbaude.py` | mērījumu tabula | `(izmantojamie, izslēgtie, paraugdati?)` |
| `parbaudit(df, p)` | `src/parbaude.py` | mērījumi, parametri | tabula ar `problemas`, `aizdomigs` |
| `paterina_sadalijums(v, popt)` | `src/analize.py` | ātrumi, a, b, c | `{iekšējie, rites, gaiss}` l/100 km |

Mērījumu, ko nevar izlabot, nedzēš: piezīmēs raksta `IZSLĒGT: iemesls`. Tad `galvenais.py` to neizmanto, bet ziņojuma pielikumā tas ir ar zvaigznīti.

## Rezultātu pārbaude (vadlīniju 4. punkta 8. solis)

Katram galvenajam rezultātam vismaz viena pārbaude: rokas aprēķins, robežgadījums vai salīdzinājums ar teoriju. Pieraksti to notebook un ziņojumā. Ierobežojumu sadaļā jāmin vismaz: konstanta lietderība η (patiesībā atkarīga no slodzes un pārnesuma), brauciena datora precizitāte, vējš un ceļa slīpums.

## Drošība mērījumos

Mērījumu braucienos vadītājs tikai vada auto. Datus pieraksta pasažieris. Lēnos ātrumus (30-50 km/h) mēra tikai tur, kur tas ir atļauts un netraucē satiksmei.

## Aizliegts

- Commitot žetonus, paroles, API atslēgas, `.env` failus.
- Dzēst vai pārrakstīt otra cilvēka darbu bez saskaņošanas.
- Izdomāt mērījumu datus vai pasniegt paraugdatus kā īstus. Ja datu nav, saki to savam cilvēkam.
