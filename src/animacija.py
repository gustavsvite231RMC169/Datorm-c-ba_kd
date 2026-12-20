"""Animācija: divi vienādi auto brauc no Rīgas uz Liepāju ar dažādiem ātrumiem.
Katram redzams brauciena laiks, iztērētā degviela un nauda. Pēdējā kadrā abi
auto ir galā, un apakšā parādās secinājums. Saglabā results/animations/.

Palaišana:  python -m src.animacija
"""
from __future__ import annotations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Rectangle
import numpy as np

from src import dati, modelis
from src.stils import KRASAS, iestatit_stilu, saglabat_grafiku

iestatit_stilu()

SAKNE = Path(__file__).resolve().parent.parent
ANIMACIJAS = SAKNE / "results" / "animations"
# Mūsu BMW E46 foto ar izgrieztu fonu (numurzīme aizmiglota, spoguļots, lai
# brauc pa labi). Ja faila nav, auto zīmē kā krāsainu taisnstūri.
AUTO_ATTELS = SAKNE / "assets" / "bmw_e46.png"


def _komats(x, cipari):
    """Skaitlis ar decimālkomatu, kā pieņemts latviešu tekstā."""
    return f"{x:.{cipari}f}".replace(".", ",")


def _laiks(h):
    """Stundas kā 'X h YY min'."""
    minutes = int(round(h * 60))
    return f"{minutes // 60} h {minutes % 60:02d} min"


def izveidot_animaciju(paterins_fn, cena, atrumi=(80, 90), attalums_km=220,
                       marsruts=("Rīga", "Liepāja"), kadri=100, beigu_kadri=30):
    """Uzzīmē animāciju (GIF) un tās pēdējo kadru (PNG un PDF ziņojumam)."""
    sakums, beigas = marsruts
    joslas = {v: y for v, y in zip(atrumi, (1.0, 0.0))}   # lēnākais augšā
    t_beigas = attalums_km / min(atrumi)                  # h, kamēr lēnākais sasniedz galu
    laiki = np.concatenate([np.linspace(0, t_beigas, kadri), np.full(beigu_kadri, t_beigas)])

    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.set_xlim(-28, attalums_km + 12)
    ax.set_ylim(-1.0, 1.55)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    ax.set_xticks(np.arange(0, attalums_km + 1, 50))
    ax.set_xlabel("Attālums no Rīgas, km")
    ax.set_title(f"{sakums}–{beigas}, {attalums_km} km: {atrumi[0]} km/h pret {atrumi[1]} km/h")

    # Ceļš katram auto, starta un finiša līnija
    for y in joslas.values():
        ax.add_patch(Rectangle((0, y - 0.2), attalums_km, 0.4, color="#D5D8DC", zorder=0))
        ax.plot([0, attalums_km], [y, y], color="white", lw=1.2, ls=(0, (6, 6)), zorder=1)
    for x, nos in ((0, sakums), (attalums_km, beigas)):
        ax.plot([x, x], [-0.25, 1.25], color="black", lw=2, zorder=1)
        ax.text(x, -0.3, nos, ha="center", va="top", fontsize=10, fontweight="bold")

    bilde = plt.imread(AUTO_ATTELS) if AUTO_ATTELS.exists() else None
    auto, teksti = {}, {}
    for v, y in joslas.items():
        if bilde is not None:
            # box_alignment=(1, 0.5): auto priekšgals ir tieši nobrauktā attāluma punktā
            a = AnnotationBbox(OffsetImage(bilde, zoom=0.16), (0, y), frameon=False, pad=0,
                               box_alignment=(1, 0.5), zorder=3)
            ax.add_artist(a)
        else:
            a = ax.add_patch(Rectangle((-18, y - 0.12), 18, 0.24, color=KRASAS["modelis"], zorder=3))
        auto[v] = a
        ax.text(3, y + 0.25, f"{v} km/h", fontsize=10.5, fontweight="bold", va="bottom")
        teksti[v] = ax.text(36, y + 0.25, "", fontsize=10.5, va="bottom")
    secinajums = ax.text(attalums_km / 2, -0.75, "", ha="center", va="center", fontsize=10.5,
                         color=KRASAS["modelis"], fontweight="bold")
    fig.tight_layout()   # lai GIF kadros nenogriežas ass nosaukums

    def kadrs(t):
        for v in atrumi:
            s = min(v * t, attalums_km)
            t_v = s / v                       # pēc finiša laiks vairs neiet
            litri = paterins_fn(v) * s / 100
            if isinstance(auto[v], AnnotationBbox):
                auto[v].xy = auto[v].xybox = (s, joslas[v])
            else:
                auto[v].set_x(s - 18)
            teksti[v].set_text(f"laiks {_laiks(t_v)},   degviela {_komats(litri, 1)} l,   "
                               f"izmaksas {_komats(litri * cena, 2)} EUR")
        if t >= t_beigas:
            v_l, v_a = min(atrumi), max(atrumi)
            d_min = (attalums_km / v_l - attalums_km / v_a) * 60
            d_eur = (paterins_fn(v_a) - paterins_fn(v_l)) * attalums_km / 100 * cena
            secinajums.set_text(f"Ar {v_a} km/h ieradīsies par {d_min:.0f} min ātrāk, "
                                f"bet degviela maksās par {_komats(d_eur, 2)} EUR vairāk")
        else:
            secinajums.set_text("")
        return [*auto.values(), *teksti.values(), secinajums]

    anim = FuncAnimation(fig, kadrs, frames=laiki, blit=False)
    ANIMACIJAS.mkdir(parents=True, exist_ok=True)
    cels = ANIMACIJAS / "divi_auto.gif"
    anim.save(cels, writer=PillowWriter(fps=20), dpi=80)   # mazāka izšķirtspēja, lai GIF nav pārāk liels
    # Pēdējais kadrs (abi auto galā) ziņojumam, jo PDF nevar rādīt GIF
    kadrs(t_beigas)
    saglabat_grafiku(fig, "animacija_kadrs")
    plt.close(fig)
    return cels


if __name__ == "__main__":
    p = dati.nolasit_auto_parametrus()
    apk = dati.apkopot_pa_atrumiem(dati.nolasit_merijumus())
    popt, _ = modelis.pielagot(apk["atrums_kmh"], apk["paterins_l100km"], apk["nenoteiktiba"])
    cels = izveidot_animaciju(lambda v: modelis.empiriskais_modelis(v, *popt), p["degvielas_cena"])
    print(f"Saglabāts: {cels}")
