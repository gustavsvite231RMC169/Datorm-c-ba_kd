"""Grafiki. Katrs grafiks atbild uz vienu pētījuma jautājumu un tiek
saglabāts mapē results/plots/ kā PNG (README, notebook) un PDF (LaTeX ziņojums).

Stils un krāsas nāk no src/stils.py, lai visi grafiki izskatās vienoti.
"""
from __future__ import annotations
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src import modelis
from src.stils import KRASAS, iestatit_stilu, saglabat_grafiku

iestatit_stilu()


def _saglabat(fig, nosaukums):
    """Saglabā PNG un PDF, aizver attēlu un atgriež PNG ceļu."""
    cels = saglabat_grafiku(fig, nosaukums.removesuffix(".png"))
    plt.close(fig)
    return cels


def paterins_pret_atrumu(apkopots, popt, p, v_opt=None, diapazons=None):
    """Jautājums: kā patēriņš atkarīgs no ātruma un vai modelis atbilst mērījumiem?"""
    v = np.linspace(30, 130, 300)
    fig, ax = plt.subplots()
    if diapazons is not None:
        ax.axvspan(*diapazons, color=KRASAS["pelēka"], alpha=0.12,
                   label="Patēriņš ≤ minimums + 0,1 l/100 km")
    ax.plot(v, modelis.teoretiskais_paterins(v, p), "--", color=KRASAS["papildu1"],
            label="Teorētiskais modelis (auto parametri)")
    ax.plot(v, modelis.empiriskais_modelis(v, *popt), color=KRASAS["modelis"],
            label="Pielāgotais modelis a/v + b + c·v²")
    ax.errorbar(apkopots["atrums_kmh"], apkopots["paterins_l100km"], yerr=apkopots["nenoteiktiba"],
                fmt="o", color=KRASAS["merijumi"], capsize=3, zorder=3,
                label="Mērījumi (abu virzienu vidējais)")
    if v_opt is not None:
        ax.axvline(v_opt, color=KRASAS["pelēka"], ls=":", label=f"Optimālais ātrums ≈ {v_opt:.0f} km/h")
    ax.set_xlabel("Ātrums v, km/h")
    ax.set_ylabel("Patēriņš Q, l/100 km")
    ax.set_title("Degvielas patēriņš atkarībā no ātruma")
    ax.legend(loc="upper left")
    return _saglabat(fig, "paterins_pret_atrumu")


def atlikumi(apkopots, popt, p):
    """Jautājums: vai modelim ir sistemātiska novirze no mērījumiem?"""
    v = apkopots["atrums_kmh"].to_numpy(dtype=float)
    q = apkopots["paterins_l100km"].to_numpy(dtype=float)
    fig, ax = plt.subplots()
    ax.axhline(0, color=KRASAS["pelēka"], lw=1)
    ax.errorbar(v - 0.8, q - modelis.empiriskais_modelis(v, *popt), yerr=apkopots["nenoteiktiba"],
                fmt="o", color=KRASAS["modelis"], capsize=3, label="Pielāgotais modelis")
    ax.errorbar(v + 0.8, q - modelis.teoretiskais_paterins(v, p), yerr=apkopots["nenoteiktiba"],
                fmt="s", color=KRASAS["papildu1"], capsize=3, label="Teorētiskais modelis")
    ax.set_xlabel("Ātrums v, km/h")
    ax.set_ylabel("Mērījums − modelis, l/100 km")
    ax.set_title("Modeļu atlikumi")
    ax.legend()
    return _saglabat(fig, "atlikumi")


def paterina_sadalijums(v, sadalijums: dict):
    """Jautājums: kur aiziet degviela pie katra ātruma?"""
    fig, ax = plt.subplots()
    ax.stackplot(v, *sadalijums.values(), labels=list(sadalijums.keys()),
                 colors=[KRASAS["papildu2"], KRASAS["papildu1"], KRASAS["merijumi"]], alpha=0.8)
    ax.set_xlabel("Ātrums v, km/h")
    ax.set_ylabel("Patēriņš Q, l/100 km")
    ax.set_title("Kur aiziet degviela (pielāgotais modelis)")
    ax.legend(loc="upper center", fontsize=9)
    return _saglabat(fig, "paterina_sadalijums")


def izmaksas_pret_laiku(atrumi, izmaksas, laiks_h, marsruts):
    """Jautājums: cik maksā ietaupītais laiks, braucot ātrāk?"""
    fig, ax = plt.subplots()
    ax.plot(laiks_h * 60, izmaksas, "o-", color=KRASAS["modelis"])
    for v, x, y in zip(atrumi, laiks_h * 60, izmaksas):
        ax.annotate(f"{v:.0f} km/h", (x, y), textcoords="offset points", xytext=(6, 4), fontsize=9)
    ax.set_xlabel("Brauciena laiks t, min")
    ax.set_ylabel("Degvielas izmaksas, EUR")
    ax.set_title(f"Izmaksas pret laiku: {marsruts}")
    return _saglabat(fig, "izmaksas_pret_laiku")


def parametru_ietekme(v, liknes: dict):
    """Jautājums: cik ļoti patēriņu maina slodze, aerodinamika, riepas un vējš?"""
    stili = [("-", KRASAS["merijumi"], 2.6), ("-", KRASAS["modelis"], 1.6), ("--", KRASAS["papildu1"], 1.6),
             ("-.", KRASAS["papildu2"], 1.6), (":", KRASAS["papildu3"], 2.0), (":", KRASAS["pelēka"], 2.0)]
    fig, ax = plt.subplots()
    for (nos, q), (ls, kr, lw) in zip(liknes.items(), stili):
        ax.plot(v, q, ls=ls, color=kr, lw=lw, label=nos)
    ax.set_xlabel("Ātrums v, km/h")
    ax.set_ylabel("Patēriņš Q, l/100 km")
    ax.set_title("Parametru ietekme uz patēriņu (kalibrētais modelis)")
    ax.legend(fontsize=9)
    return _saglabat(fig, "parametru_ietekme")


def virzieni(df):
    """Jautājums: vai vējš vai ceļa slīpums ietekmē mērījumus (virziens A pret B)?"""
    fig, ax = plt.subplots()
    for virz, marker, kr, nobide in (("A", "^", KRASAS["papildu2"], -0.8), ("B", "v", KRASAS["papildu1"], 0.8)):
        d = df[df["virziens"] == virz]
        ax.plot(d["atrums_kmh"] + nobide, d["paterins_l100km"], marker, color=kr, ms=7, ls="none",
                label=f"Virziens {virz}")
    vid = df.groupby("atrums_kmh")["paterins_l100km"].mean()
    ax.plot(vid.index, vid.values, color=KRASAS["merijumi"], lw=1.2, label="Visu mērījumu vidējais")
    ax.set_xlabel("Ātrums v, km/h")
    ax.set_ylabel("Patēriņš Q, l/100 km")
    ax.set_title("Mērījumi pa virzieniem")
    ax.legend()
    return _saglabat(fig, "virzieni")
