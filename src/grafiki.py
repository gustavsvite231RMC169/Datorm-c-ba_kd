"""Grafiki. Katrs grafiks atbild uz vienu pētījuma jautājumu un tiek
saglabāts mapē results/plots/ kā PNG (README, notebook) un PDF (LaTeX ziņojums).

Stils un krāsas nāk no src/stils.py, lai visi grafiki izskatās vienoti.
"""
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


def paterins_pret_atrumu(apkopots, popt, p, v_opt=None, v_opt_intervals=None):
    """Jautājums: kā patēriņš atkarīgs no ātruma un vai modelis atbilst mērījumiem?"""
    v = np.linspace(30, 130, 300)
    fig, ax = plt.subplots()
    if v_opt_intervals is not None:
        ax.axvspan(*v_opt_intervals, color=KRASAS["pelēka"], alpha=0.12,
                   label="Optimālā ātruma 95 % intervāls (bootstrap)")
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


def pretestibas_sadalijums(p):
    """Jautājums: kurš pretestības spēks dominē pie kāda ātruma?"""
    v = np.linspace(10, 140, 300)
    f_gaisa, f_rites = modelis.pretestibas_speki(v, p)
    fig, ax = plt.subplots()
    ax.stackplot(v, f_rites, f_gaisa, labels=["Rites pretestība", "Gaisa pretestība"],
                 colors=[KRASAS["papildu2"], KRASAS["merijumi"]], alpha=0.75)
    krustp = v[np.argmin(np.abs(f_gaisa - f_rites))]
    ax.axvline(krustp, color=KRASAS["pelēka"], ls=":", label=f"Spēki vienādi pie ≈ {krustp:.0f} km/h")
    ax.set_xlabel("Ātrums v, km/h")
    ax.set_ylabel("Spēks F, N")
    ax.set_title("Pretestības spēku sadalījums")
    ax.legend(loc="upper left")
    return _saglabat(fig, "pretestibas_sadalijums")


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
    ax.set_title("Parametru ietekme uz patēriņu (teorētiskais modelis)")
    ax.legend(fontsize=9)
    return _saglabat(fig, "parametru_ietekme")


def optimala_atruma_sadalijums(paraugi, v_opt):
    """Jautājums: cik droši zinām visekonomiskāko ātrumu?"""
    fig, ax = plt.subplots()
    ax.hist(paraugi, bins=30, color=KRASAS["merijumi"], alpha=0.85, edgecolor="white")
    lo, hi = np.percentile(paraugi, [2.5, 97.5])
    ax.axvline(v_opt, color=KRASAS["modelis"], lw=2, label=f"No visiem datiem: {v_opt:.1f} km/h")
    for x in (lo, hi):
        ax.axvline(x, color=KRASAS["pelēka"], ls="--")
    ax.plot([], [], color=KRASAS["pelēka"], ls="--", label=f"95 % intervāls: {lo:.0f}…{hi:.0f} km/h")
    ax.set_xlabel("Optimālais ātrums v_opt, km/h")
    ax.set_ylabel("Bootstrap atkārtojumu skaits")
    ax.set_title("Optimālā ātruma nenoteiktība")
    ax.legend()
    return _saglabat(fig, "optimala_atruma_sadalijums")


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


def modelu_salidzinajums(rez: dict):
    """Jautājums: vai modelis ar apgriezieniem apraksta mērījumus labāk nekā klasiskais?"""
    q = rez["q_merits"]
    fig, ax = plt.subplots(figsize=(5.2, 4.8))
    robezas = [q.min() * 0.95, q.max() * 1.05]
    ax.plot(robezas, robezas, color=KRASAS["pelēka"], lw=1, label="Ideāla sakritība")
    ax.plot(q, rez["q_klasiskais"], "o", color=KRASAS["modelis"], alpha=0.8,
            label=f"Klasiskais a/v + b + c·v² (RMSE {rez['novertejums_klasiskais']['RMSE']:.2f})")
    ax.plot(q, rez["q_apgr"], "s", color=KRASAS["papildu1"], alpha=0.8,
            label=f"Ar apgriezieniem (RMSE {rez['novertejums_apgr']['RMSE']:.2f})")
    ax.set_xlim(robezas); ax.set_ylim(robezas)
    ax.set_xlabel("Izmērītais patēriņš, l/100 km")
    ax.set_ylabel("Modeļa patēriņš, l/100 km")
    ax.set_title("Modeļu salīdzinājums")
    ax.legend(fontsize=9)
    return _saglabat(fig, "modelu_salidzinajums")
