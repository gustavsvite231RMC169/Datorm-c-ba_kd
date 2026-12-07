"""Galvenais skripts: nolasa datus, pielāgo modeli, aprēķina optimālo ātrumu
un izmaksas, saglabā grafikus.

Palaišana no repozitorija saknes:  python -m src.galvenais
"""
import numpy as np

from src import dati, grafiki, modelis

MARSRUTS = "Rīga–Liepāja"
ATTALUMS_KM = 220
SALIDZINAMIE_ATRUMI = [70, 80, 90, 100, 110]


def main():
    p = dati.nolasit_auto_parametrus()
    merijumi = dati.nolasit_merijumus()
    apkopots = dati.apkopot_pa_atrumiem(merijumi)
    print("Apkopotie mērījumi:\n", apkopots.to_string(index=False), "\n")

    # 1. Modeļa pielāgošana
    popt, perr = modelis.pielagot(
        apkopots["atrums_kmh"], apkopots["paterins_l100km"], apkopots["nenoteiktiba"]
    )
    for nos, val, err in zip("abc", popt, perr):
        print(f"{nos} = {val:.4g} ± {err:.2g}")
    print("Fizikālā interpretācija (pie pieņemtās eta):", modelis.interpretet(popt, p), "\n")

    # 2. Optimālais ātrums
    v_opt, q_min = modelis.optimalais_atrums(lambda v: modelis.empiriskais_modelis(v, *popt))
    print(f"Optimālais ātrums: {v_opt:.1f} km/h, patēriņš {q_min:.2f} l/100 km\n")

    # 3. Izmaksu kalkulators
    paterins_fn = lambda v: modelis.empiriskais_modelis(v, *popt)
    atrumi = np.array(SALIDZINAMIE_ATRUMI, dtype=float)
    litri, eur, laiks = modelis.brauciena_izmaksas(
        atrumi, ATTALUMS_KM, paterins_fn, p["degvielas_cena"]
    )
    print(f"Maršruts {MARSRUTS} ({ATTALUMS_KM} km):")
    for v, l, e, t in zip(atrumi, litri, eur, laiks):
        print(f"  {v:5.0f} km/h: {l:5.1f} l, {e:6.2f} EUR, {t * 60:5.0f} min")

    # TODO: parametru izpēte (masa, jumta bagāžnieks, vējš, riepu spiediens)
    # TODO: rokas aprēķina salīdzinājums un salīdzinājums ar WLTP datiem

    # 4. Grafiki
    for cels in (
        grafiki.paterins_pret_atrumu(apkopots, popt, p, v_opt),
        grafiki.pretestibas_sadalijums(p),
        grafiki.izmaksas_pret_laiku(atrumi, eur, laiks, MARSRUTS),
    ):
        print("Saglabāts:", cels)


if __name__ == "__main__":
    main()
