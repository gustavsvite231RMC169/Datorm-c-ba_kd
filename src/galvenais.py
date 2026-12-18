"""Galvenais skripts: viss ceļš no mērījumiem līdz ziņojuma skaitļiem.

  1. nolasa datus un pārbauda to ticamību (src/parbaude.py),
  2. pielāgo modeli, atrod optimālo ātrumu un praktiski vienāda patēriņa diapazonu,
  3. aprēķina patēriņa sadalījumu, izmaksas, parametru ietekmi, rokas pārbaudi un vēju,
  4. saglabā grafikus un animāciju,
  5. eksportē rezultātus uz results/rezultati.json un report/generets/ (LaTeX).

Palaišana no repozitorija saknes:  python -m src.galvenais
Ātrāk (bez animācijas):           python -m src.galvenais --bez-animacijas

Mērījumu izslēgšana: ja mērījums ir kļūdains un to nevar izlabot, tabulas
kolonnā 'piezimes' ieraksti "IZSLĒGT: iemesls". Rinda paliek datos (godīgums),
bet analīzē netiek izmantota, un ziņojumā tiek norādīts izslēgto skaits.
"""
from __future__ import annotations
import sys
import warnings

import numpy as np
import pandas as pd

from src import analize, animacija, dati, eksports, grafiki, modelis, parbaude

MARSRUTS = "Rīga–Liepāja"
ATTALUMS_KM = 220
# Latvijā ārpus apdzīvotām vietām atļauts līdz 90 km/h, tāpēc salīdzinām likumīgos ātrumus
SALIDZINAMIE_ATRUMI = [60, 70, 80, 90]
IZMAKSU_PARIS = (80, 90)   # ātrumi, kurus salīdzinām ziņojuma secinājumos
ROKAS_ATRUMS = 90          # ātrums, kuram rokas aprēķins ir ziņojumā
PIELAIDE = 0.1             # l/100 km, brauciena datora izšķirtspēja
SADALIJUMA_ATRUMI = (50, 90)


def main(ar_animaciju=True):
    p = dati.nolasit_auto_parametrus()
    csv_tukss = pd.read_csv(dati.MERIJUMI).empty
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # brīdinājumu par paraugdatiem izdrukājam paši zemāk
        visi = dati.nolasit_merijumus()
    merijumi, izslegtie, paraugs_atzime = parbaude.atdalit_izslegtos(visi)
    paraugdati = csv_tukss or paraugs_atzime
    if paraugdati:
        print("!" * 70 + "\n! UZMANĪBU: tiek izmantoti PARAUGDATI (tukšs data/merijumi.csv vai piezīmēs PARAUGS).\n"
              "! Rezultātus nedrīkst izmantot ziņojumā.\n" + "!" * 70 + "\n")

    # 0. Datu pārbaude: visās rindās un pēc izslēgšanas
    aizdomigas_visas = int(parbaude.parbaudit(visi, p)["aizdomigs"].sum())
    aizdomigas = int(parbaude.parbaudit(merijumi, p)["aizdomigs"].sum())
    if len(izslegtie):
        print(f"Izslēgtas {len(izslegtie)} rindas (piezīmēs IZSLĒGT):")
        for _, r in izslegtie.iterrows():
            print(f"  {r['atrums_kmh']:g} km/h {r['virziens']}: {r['piezimes']}")
    if aizdomigas:
        print(f"BRĪDINĀJUMS: {aizdomigas} aizdomīgas rindas joprojām analīzē. Detaļas: python -m src.parbaude\n")

    apkopots = dati.apkopot_pa_atrumiem(merijumi)
    print("Apkopotie mērījumi:\n", apkopots.to_string(index=False), "\n")

    # 1. Modeļa pielāgošana un novērtējums
    popt, perr = modelis.pielagot(
        apkopots["atrums_kmh"], apkopots["paterins_l100km"], apkopots["nenoteiktiba"]
    )
    for nos, val, err in zip("abc", popt, perr):
        print(f"{nos} = {val:.4g} ± {err:.2g}")
    interp = modelis.interpretet(popt, p)
    nov = modelis.novertet(apkopots["paterins_l100km"], modelis.empiriskais_modelis(apkopots["atrums_kmh"], *popt))
    nobide = analize.teorijas_nobide(apkopots, p)
    print("Fizikālā interpretācija (pie pieņemtās eta):", {k: round(float(v), 4) for k, v in interp.items()})
    print(f"Pielāgotais modelis: R² = {nov['R2']:.3f}, RMSE = {nov['RMSE']:.2f} l/100 km")
    print(f"Mērījumi pārsniedz teoriju ar pieņemtajiem parametriem par {nobide['nobide_proc'].min():.0f}"
          f"…{nobide['nobide_proc'].max():.0f} % (vidēji {nobide['nobide_proc'].mean():.0f} %)\n")

    # 2. Optimālais ātrums un praktiski vienāda patēriņa diapazons
    paterins_fn = lambda v: modelis.empiriskais_modelis(v, *popt)
    v_opt, q_min = modelis.optimalais_atrums(paterins_fn)
    v_analit = (popt[0] / (2 * popt[2])) ** (1 / 3)   # dQ/dv = 0  =>  v = (a / 2c)^(1/3)
    diap = modelis.praktiskais_diapazons(paterins_fn, PIELAIDE)
    v_opt_teor, _ = modelis.optimalais_atrums(lambda v: modelis.teoretiskais_paterins(v, p))
    print(f"Optimālais ātrums: {v_opt:.1f} km/h (analītiski {v_analit:.1f}), patēriņš {q_min:.2f} l/100 km")
    print(f"  patēriņš ≤ minimums + {PIELAIDE} l/100 km: {diap[0]:.0f}…{diap[1]:.0f} km/h")
    print(f"  teorētiskais modelis: {v_opt_teor:.1f} km/h\n")

    # 3. Kur aiziet degviela
    sad = {v: {k: float(x[0]) for k, x in analize.paterina_sadalijums([v], popt).items()} for v in SADALIJUMA_ATRUMI}
    for v, d in sad.items():
        kop = sum(d.values())
        print(f"{v} km/h: " + ", ".join(f"{k} {100 * x / kop:.0f} %" for k, x in d.items()))
    print()

    # 4. Izmaksu kalkulators (likumīgi ātrumi)
    atrumi = np.array(SALIDZINAMIE_ATRUMI, dtype=float)
    litri, eur, laiks = modelis.brauciena_izmaksas(atrumi, ATTALUMS_KM, paterins_fn, p["degvielas_cena"])
    izm = pd.DataFrame({"atrums_kmh": atrumi, "litri": litri, "eur": eur, "laiks_min": laiks * 60})
    print(f"Maršruts {MARSRUTS} ({ATTALUMS_KM} km):")
    print(izm.round(2).to_string(index=False))
    v_l, v_a = IZMAKSU_PARIS
    (_, e_l, t_l), (_, e_a, t_a) = (modelis.brauciena_izmaksas(np.array([x], float), ATTALUMS_KM, paterins_fn,
                                                               p["degvielas_cena"]) for x in (v_l, v_a))
    d_eur, d_min = float(e_a[0] - e_l[0]), float((t_l[0] - t_a[0]) * 60)
    print(f"  {v_a} pret {v_l} km/h: +{d_eur:.2f} EUR, −{d_min:.0f} min → {d_eur / (d_min / 60):.2f} EUR par stundu\n")

    # 5. Parametru ietekme: modelis, kas kalibrēts pēc mērījumiem
    p_kal = modelis.kalibreti_parametri(popt, p)
    ietekme = analize.parametru_ietekmes_tabula(p_kal, atrums_kmh=ROKAS_ATRUMS)
    print("Parametru ietekme (kalibrētais modelis):\n", ietekme.round(2).to_string(index=False), "\n")

    # 6. Rokas aprēķins (rezultātu pārbaude, teorētiskais modelis)
    rokas = analize.rokas_aprekins(ROKAS_ATRUMS, p)
    print(f"Rokas aprēķins pie {ROKAS_ATRUMS} km/h:", {k: round(v, 3) for k, v in rokas.items()}, "\n")

    # 7. Virzieni un efektīvais vējš
    vejs = analize.efektivais_vejs(merijumi, p)
    vejs_med = float(np.nanmedian(vejs["vejs_ms"]))
    print(f"Efektīvais vējš (ar slīpumu) virzienā A: mediāna {vejs_med:.1f} m/s\n")

    # 8. Grafiki (līknes tikai izmērītajā ātrumu diapazonā, bez ekstrapolācijas)
    v = np.linspace(apkopots["atrums_kmh"].min(), apkopots["atrums_kmh"].max(), 300)
    celi = [
        grafiki.paterins_pret_atrumu(apkopots, popt, p, v_opt, diap),
        grafiki.atlikumi(apkopots, popt, p),
        grafiki.paterina_sadalijums(v, analize.paterina_sadalijums(v, popt)),
        grafiki.izmaksas_pret_laiku(atrumi, eur, laiks, MARSRUTS),
        grafiki.parametru_ietekme(v, analize.parametru_ietekme(p_kal, v)),
        grafiki.virzieni(merijumi),
    ]
    if ar_animaciju:
        celi.append(animacija.izveidot_animaciju(paterins_fn, p["degvielas_cena"]))
    for c in celi:
        print("Saglabāts:", c)

    # 9. Eksports
    rez = {
        "paraugdati": paraugdati,
        "merijumu_skaits": int(merijumi["paterins_l100km"].notna().sum()),
        "atrumu_skaits": int(apkopots["atrums_kmh"].nunique()),
        "atrums_min": float(apkopots["atrums_kmh"].min()),
        "atrums_max": float(apkopots["atrums_kmh"].max()),
        "aizdomigas_rindas": aizdomigas_visas,
        "aizdomigas_atlikusas": aizdomigas,
        "izslegtas_rindas": int(len(izslegtie)),
        "parametri": {k: v for k, v in p.items() if isinstance(v, float)},
        "pielagosana": {"a": popt[0], "b": popt[1], "c": popt[2],
                        "a_err": perr[0], "b_err": perr[1], "c_err": perr[2],
                        **interp, "R2": nov["R2"], "RMSE": nov["RMSE"]},
        "teorija": {"nobide_min": float(nobide["nobide_proc"].min()),
                    "nobide_max": float(nobide["nobide_proc"].max()),
                    "nobide_vid": float(nobide["nobide_proc"].mean())},
        "v_opt": v_opt, "v_analit": v_analit, "q_min": q_min, "v_opt_teor": v_opt_teor,
        "diapazons": {"no": diap[0], "lidz": diap[1], "pielaide": PIELAIDE},
        "sadalijums": sad,
        "izmaksas": {"marsruts": MARSRUTS, "attalums_km": ATTALUMS_KM,
                     "v_lenais": v_l, "v_atrais": v_a,
                     "starpiba_eur": d_eur, "starpiba_min": d_min, "eur_par_stundu": d_eur / (d_min / 60)},
        "rokas": {"v_kmh": ROKAS_ATRUMS, **rokas},
        "vejs_mediana": vejs_med,
    }
    print("Saglabāts:", eksports.json_rezultati(rez))
    print("Saglabāts:", eksports.latex_makro(rez))
    eksports.latex_tabulas(apkopots, popt, visi, ietekme, izm, modelis.empiriskais_modelis)
    eksports.kopet_attelus()
    print("Ziņojuma dati atjaunināti: report/generets/ un report/atteli/")


if __name__ == "__main__":
    main(ar_animaciju="--bez-animacijas" not in sys.argv)
