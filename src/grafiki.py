"""Grafiki. Katrs grafiks atbild uz vienu pētījuma jautājumu un tiek
saglabāts mapē results/plots/."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src import modelis

PLOTS = Path(__file__).resolve().parent.parent / "results" / "plots"


def _saglabat(fig, nosaukums):
    PLOTS.mkdir(parents=True, exist_ok=True)
    cels = PLOTS / nosaukums
    fig.savefig(cels, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return cels


def paterins_pret_atrumu(apkopots, popt, p, v_opt=None):
    """Jautājums: kā patēriņš atkarīgs no ātruma un vai modelis atbilst mērījumiem?"""
    v = np.linspace(30, 130, 300)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.errorbar(
        apkopots["atrums_kmh"], apkopots["paterins_l100km"], yerr=apkopots["nenoteiktiba"],
        fmt="o", capsize=3, label="Mērījumi (abu virzienu vidējais)",
    )
    ax.plot(v, modelis.empiriskais_modelis(v, *popt), label="Pielāgotais modelis a/v + b + c·v²")
    ax.plot(v, modelis.teoretiskais_paterins(v, p), "--", label="Teorētiskais modelis (auto parametri)")
    if v_opt is not None:
        ax.axvline(v_opt, color="grey", ls=":", label=f"Optimālais ātrums ≈ {v_opt:.0f} km/h")
    ax.set_xlabel("Ātrums v, km/h")
    ax.set_ylabel("Patēriņš Q, l/100 km")
    ax.set_title("Degvielas patēriņš atkarībā no ātruma")
    ax.grid(alpha=0.3)
    ax.legend()
    return _saglabat(fig, "paterins_pret_atrumu.png")


def pretestibas_sadalijums(p):
    """Jautājums: kurš pretestības spēks dominē pie kāda ātruma?"""
    v = np.linspace(10, 140, 300)
    f_gaisa, f_rites = modelis.pretestibas_speki(v, p)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.stackplot(v, f_rites, f_gaisa, labels=["Rites pretestība", "Gaisa pretestība"], alpha=0.8)
    ax.set_xlabel("Ātrums v, km/h")
    ax.set_ylabel("Spēks F, N")
    ax.set_title("Pretestības spēku sadalījums")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left")
    return _saglabat(fig, "pretestibas_sadalijums.png")


def izmaksas_pret_laiku(atrumi, izmaksas, laiks_h, marsruts):
    """Jautājums: cik maksā ietaupītais laiks, braucot ātrāk?"""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(laiks_h * 60, izmaksas, "o-")
    for v, x, y in zip(atrumi, laiks_h * 60, izmaksas):
        ax.annotate(f"{v:.0f} km/h", (x, y), textcoords="offset points", xytext=(5, 5), fontsize=8)
    ax.set_xlabel("Brauciena laiks t, min")
    ax.set_ylabel("Degvielas izmaksas, EUR")
    ax.set_title(f"Izmaksas pret laiku: {marsruts}")
    ax.grid(alpha=0.3)
    return _saglabat(fig, "izmaksas_pret_laiku.png")
