"""Animācija: divi auto brauc vienu maršrutu ar dažādiem ātrumiem, katram
redzams iztērētās degvielas un naudas skaitītājs. Saglabā results/animations/.

Palaišana:  python -m src.animacija
"""
from __future__ import annotations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
import numpy as np

from src import dati, modelis
from src.stils import KRASAS, iestatit_stilu, saglabat_grafiku

iestatit_stilu()

SAKNE = Path(__file__).resolve().parent.parent
ANIMACIJAS = SAKNE / "results" / "animations"
# Mūsu BMW E46 foto ar izgrieztu fonu (numurzīme aizmiglota, spoguļots, lai
# brauc pa labi). Ja faila nav, auto zīmē kā kvadrātu.
AUTO_ATTELS = SAKNE / "assets" / "bmw_e46.png"


def izveidot_animaciju(paterins_fn, cena, atrumi=(90, 110), attalums_km=220,
                       marsruts="Rīga–Liepāja", kadri=120):
    v1, v2 = atrumi
    t_beigas = attalums_km / min(atrumi)  # h, kamēr lēnākais sasniedz galu
    laiki = np.linspace(0, t_beigas, kadri)

    fig, ax = plt.subplots(figsize=(8, 3))
    ax.set_xlim(0, attalums_km * 1.04)
    ax.set_ylim(-1, 2)
    ax.set_yticks([0, 1], [f"{v1} km/h", f"{v2} km/h"])
    ax.set_xlabel("Attālums, km")
    ax.set_title(f"{marsruts} ({attalums_km} km)")
    ax.grid(False)
    auto1, = ax.plot([], [], "s", ms=12, color=KRASAS["papildu1"])
    if AUTO_ATTELS.exists():
        # Ātrākais auto ir mūsu BMW foto; xybox novieto attēla centru (s, y)
        bilde = OffsetImage(plt.imread(AUTO_ATTELS), zoom=0.13)
        auto2 = AnnotationBbox(bilde, (0, 1), frameon=False, pad=0,
                               box_alignment=(0.5, 0.5))
        ax.add_artist(auto2)
    else:
        auto2, = ax.plot([], [], "s", ms=12, color=KRASAS["modelis"])
    teksts1 = ax.text(0, -0.5, "")
    teksts2 = ax.text(0, 1.5, "")

    def kadrs(t):
        rezultati = []
        for v, y, auto, teksts in ((v1, 0, auto1, teksts1), (v2, 1, auto2, teksts2)):
            s = min(v * t, attalums_km)
            litri = paterins_fn(v) * s / 100
            if isinstance(auto, AnnotationBbox):
                auto.xybox = auto.xy = (s, y)
            else:
                auto.set_data([s], [y])
            teksts.set_text(f"{litri:.2f} l   {litri * cena:.2f} EUR")
            rezultati += [auto, teksts]
        return rezultati

    anim = FuncAnimation(fig, kadrs, frames=laiki, blit=True)
    ANIMACIJAS.mkdir(parents=True, exist_ok=True)
    cels = ANIMACIJAS / "divi_auto.gif"
    anim.save(cels, writer=PillowWriter(fps=20))
    # Pēdējais kadrs (abi auto galā) ziņojumam, jo PDF nevar rādīt GIF
    kadrs(t_beigas)
    saglabat_grafiku(fig, "animacija_kadrs")
    plt.close(fig)
    return cels


if __name__ == "__main__":
    p = dati.nolasit_auto_parametrus()
    cels = izveidot_animaciju(lambda v: modelis.teoretiskais_paterins(v, p), p["degvielas_cena"])
    print(f"Saglabāts: {cels}")
