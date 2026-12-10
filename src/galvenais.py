"""Galvenais skripts: viss ceļš no mērījumiem līdz ziņojuma skaitļiem.

  1. nolasa datus un pārbauda to ticamību (src/parbaude.py),
  2. pielāgo modeli, atrod optimālo ātrumu un tā nenoteiktību,
  3. aprēķina izmaksas, parametru ietekmi, rokas pārbaudi, vēju un apgriezienu modeli,
  4. saglabā grafikus un animāciju,
  5. eksportē rezultātus uz results/rezultati.json un report/generets/ (LaTeX).

Palaišana no repozitorija saknes:  python -m src.galvenais
Ātrāk (bez animācijas):           python -m src.galvenais --bez-animacijas

Mērījumu izslēgšana: ja mērījums ir kļūdains un to nevar izlabot, tabulas
kolonnā 'piezimes' ieraksti "IZSLĒGT: iemesls". Rinda paliek datos (godīgums),
bet analīzē netiek izmantota, un ziņojumā tiek norādīts izslēgto skaits.
"""
import sys
import warnings

import numpy as np
import pandas as pd

from src import analize, animacija, dati, eksports, grafiki, modelis, parbaude

MARSRUTS = "Rīga–Liepāja"
ATTALUMS_KM = 220
SALIDZINAMIE_ATRUMI = [70, 80, 90, 100, 110]
ROKAS_ATRUMS = 90          # ātrums, kuram rokas aprēķins ir ziņojumā
BOOTSTRAP_N = 1000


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
    nov_t = modelis.novertet(apkopots["paterins_l100km"], modelis.teoretiskais_paterins(apkopots["atrums_kmh"], p))
    print("Fizikālā interpretācija (pie pieņemtās eta):", {k: round(float(v), 4) for k, v in interp.items()})
    print(f"Pielāgotais modelis: R² = {nov['R2']:.3f}, RMSE = {nov['RMSE']:.2f} l/100 km")
    print(f"Teorētiskais modelis: R² = {nov_t['R2']:.3f}, RMSE = {nov_t['RMSE']:.2f} l/100 km\n")

    # 2. Optimālais ātrums un tā nenoteiktība
    paterins_fn = lambda v: modelis.empiriskais_modelis(v, *popt)
    v_opt, q_min = modelis.optimalais_atrums(paterins_fn)
    v_opt_teor, _ = modelis.optimalais_atrums(lambda v: modelis.teoretiskais_paterins(v, p))
    bs = analize.bootstrap_optimalais_atrums(merijumi, n_atkartojumi=BOOTSTRAP_N)
    print(f"Optimālais ātrums: {v_opt:.1f} km/h, patēriņš {q_min:.2f} l/100 km")
    print(f"  bootstrap: {bs['videjais']:.1f} ± {bs['std']:.1f} km/h, 95 % intervāls "
          f"{bs['p2_5']:.0f}…{bs['p97_5']:.0f} km/h ({bs['n']} atkārtojumi)")
    print(f"  teorētiskais modelis: {v_opt_teor:.1f} km/h\n")

    # 3. Izmaksu kalkulators
    atrumi = np.array(SALIDZINAMIE_ATRUMI, dtype=float)
    litri, eur, laiks = modelis.brauciena_izmaksas(atrumi, ATTALUMS_KM, paterins_fn, p["degvielas_cena"])
    izm = pd.DataFrame({"atrums_kmh": atrumi, "litri": litri, "eur": eur, "laiks_min": laiks * 60})
    print(f"Maršruts {MARSRUTS} ({ATTALUMS_KM} km):")
    print(izm.round(2).to_string(index=False))
    d_eur, d_min = eur[-1] - eur[0], (laiks[0] - laiks[-1]) * 60
    print(f"  {atrumi[-1]:.0f} pret {atrumi[0]:.0f} km/h: +{d_eur:.2f} EUR, −{d_min:.0f} min "
          f"→ {d_eur / (d_min / 60):.2f} EUR par ietaupīto stundu\n")

    # 4. Parametru ietekme (teorētiskais modelis)
    ietekme = analize.parametru_ietekmes_tabula(p, atrums_kmh=ROKAS_ATRUMS)
    print("Parametru ietekme:\n", ietekme.round(2).to_string(index=False), "\n")

    # 5. Rokas aprēķins (rezultātu pārbaude)
    rokas = analize.rokas_aprekins(ROKAS_ATRUMS, p)
    print(f"Rokas aprēķins pie {ROKAS_ATRUMS} km/h:", {k: round(v, 3) for k, v in rokas.items()}, "\n")

    # 6. Virzieni un efektīvais vējš
    vejs = analize.efektivais_vejs(merijumi, p)
    vejs_med = float(np.nanmedian(vejs["vejs_ms"]))
    print(f"Efektīvais vējš (ar slīpumu) virzienā A: mediāna {vejs_med:.1f} m/s\n")

    # 7. Apgriezienu modelis
    ap = analize.apgriezienu_modelis(merijumi, p, popt)
    if ap:
        k = ap["koef"]
        print(f"Apgriezienu modelis: P0 = {k['P0']:.0f} ± {k['P0_std']:.0f} W, "
              f"k_n = {k['k_n']:.2f} ± {k['k_n_std']:.2f} W/(apgr./min), eta = {k['eta']:.3f} ± {k['eta_std']:.3f}")
        print(f"  RMSE: ar apgriezieniem {ap['novertejums_apgr']['RMSE']:.2f}, "
              f"klasiskais {ap['novertejums_klasiskais']['RMSE']:.2f} l/100 km\n")

    # 8. Grafiki
    v = np.linspace(30, 130, 300)
    celi = [
        grafiki.paterins_pret_atrumu(apkopots, popt, p, v_opt, (bs["p2_5"], bs["p97_5"])),
        grafiki.atlikumi(apkopots, popt, p),
        grafiki.pretestibas_sadalijums(p),
        grafiki.izmaksas_pret_laiku(atrumi, eur, laiks, MARSRUTS),
        grafiki.parametru_ietekme(v, analize.parametru_ietekme(p, v)),
        grafiki.optimala_atruma_sadalijums(bs["paraugi"], v_opt),
        grafiki.virzieni(merijumi),
    ]
    if ap:
        celi.append(grafiki.modelu_salidzinajums(ap))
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
                        **interp, "R2": nov["R2"], "RMSE": nov["RMSE"],
                        "R2_teor": nov_t["R2"], "RMSE_teor": nov_t["RMSE"]},
        "v_opt": v_opt, "q_min": q_min, "v_opt_teor": v_opt_teor,
        "bootstrap": bs,
        "izmaksas": {"marsruts": MARSRUTS, "attalums_km": ATTALUMS_KM,
                     "v_lenais": atrumi[0], "v_atrais": atrumi[-1],
                     "starpiba_eur": d_eur, "starpiba_min": d_min, "eur_par_stundu": d_eur / (d_min / 60)},
        "rokas": {"v_kmh": ROKAS_ATRUMS, **rokas},
        "vejs_mediana": vejs_med,
        "apgr_modelis": ap,
    }
    print("Saglabāts:", eksports.json_rezultati(rez))
    print("Saglabāts:", eksports.latex_makro(rez))
    eksports.latex_tabulas(apkopots, popt, visi, ietekme, izm, modelis.empiriskais_modelis)
    eksports.kopet_attelus()
    print("Ziņojuma dati atjaunināti: report/generets/ un report/atteli/")


if __name__ == "__main__":
    main(ar_animaciju="--bez-animacijas" not in sys.argv)
