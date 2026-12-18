"""Kopīgais grafiku stils visam projektam.

Lieto katrā notebook vai skriptā, kas zīmē grafikus:

    from src.stils import iestatit_stilu, saglabat_grafiku, KRASAS
    iestatit_stilu()
    fig, ax = plt.subplots()
    ax.plot(t, T, "o", color=KRASAS["merijumi"], label="Mērījumi")
    saglabat_grafiku(fig, "atdzisana")

Tā visi grafiki izskatās vienādi, neatkarīgi no tā, kurš tos zīmēja.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from cycler import cycler

# Repo sakne: šis fails ir src/stils.py, tāpēc sakne ir vienu līmeni augstāk.
REPO_SAKNE = Path(__file__).resolve().parents[1]
GRAFIKU_MAPE = REPO_SAKNE / "results" / "plots"

# Mierīga, kontrastaina palete. Mērījumi un modelis vienmēr ar savu krāsu,
# lai lasītājs uzreiz redz, kas ir dati un kas ir teorija.
KRASAS = {
    "merijumi": "#2E5266",  # tumši zilganpelēka
    "modelis": "#C8553D",   # terakota
    "papildu1": "#5B8E7D",  # salvijas zaļa
    "papildu2": "#B08D57",  # okera
    "papildu3": "#7A5C8E",  # klusināta plūmju
    "pelēka": "#6C757D",    # palīglīnijām, robežām
}


def iestatit_stilu():
    """Iestata Matplotlib parametrus visiem turpmākajiem grafikiem."""
    mpl.rcParams.update({
        # Izmēri: der gan notebook, gan A4 ziņojumam vienā kolonnā
        "figure.figsize": (6.4, 4.0),
        "figure.dpi": 110,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        # Teksts
        "font.size": 11,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "legend.fontsize": 10,
        # Asis: bez augšējās un labās malas, smalks režģis fonā
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": "#D9D9D9",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        # Līnijas un punkti
        "lines.linewidth": 1.8,
        "lines.markersize": 5,
        "axes.prop_cycle": cycler(color=list(KRASAS.values())),
        "legend.frameon": False,
    })


def saglabat_grafiku(fig, nosaukums):
    """Saglabā grafiku mapē results/plots kā PNG (README) un PDF (LaTeX ziņojumam).

    Args:
        fig: Matplotlib Figure objekts.
        nosaukums: faila nosaukums bez paplašinājuma, piem. "atdzisana_ar_vaku".

    Returns:
        Ceļš uz saglabāto PNG failu.
    """
    GRAFIKU_MAPE.mkdir(parents=True, exist_ok=True)
    png = GRAFIKU_MAPE / f"{nosaukums}.png"
    fig.savefig(png)
    fig.savefig(GRAFIKU_MAPE / f"{nosaukums}.pdf")
    return png
