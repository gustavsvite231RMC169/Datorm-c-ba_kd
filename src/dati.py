"""Datu nolasīšana un sākotnējā apstrāde.

Visi mērījumi tiek lasīti no CSV failiem mapē data/ (vadlīnijas aizliedz
datus ievadīt tikai kodā).
"""
from __future__ import annotations
from pathlib import Path

import numpy as np
import pandas as pd

SAKNE = Path(__file__).resolve().parent.parent
DATI = SAKNE / "data"
MERIJUMI = DATI / "merijumi.csv"
AUTO = DATI / "auto_parametri.csv"


def nolasit_merijumus(cels: Path | None = None) -> pd.DataFrame:
    """Nolasa mērījumus no data/merijumi.csv (vai dotā CSV faila)."""
    df = pd.read_csv(Path(cels) if cels else MERIJUMI)
    if df.empty:
        raise ValueError("Mērījumu failā nav datu. Palaid: python -m src.importet_tabulu")
    return df


def nolasit_auto_parametrus(cels: Path | None = None) -> dict:
    """Nolasa auto parametrus kā vārdnīcu {parametrs: vērtība}.

    Skaitliskās vērtības pārveido par float, pārējās atstāj kā tekstu.
    """
    df = pd.read_csv(cels or AUTO, dtype=str).fillna("")
    parametri = {}
    for nosaukums, vertiba in zip(df["parametrs"], df["vertiba"]):
        try:
            parametri[nosaukums] = float(vertiba)
        except ValueError:
            parametri[nosaukums] = vertiba
    return parametri


def apkopot_pa_atrumiem(df: pd.DataFrame) -> pd.DataFrame:
    """Katram ātrumam aprēķina vidējo patēriņu un tā nenoteiktību.

    Vispirms vidējo katram virzienam (lai vējš un slīpums kompensējas),
    tad abu virzienu vidējo. Nenoteiktība = vidējā standartkļūda
    (std / sqrt(n)) no visiem atsevišķajiem mērījumiem.
    """
    pa_virzieniem = (
        df.groupby(["atrums_kmh", "virziens"])["paterins_l100km"].mean().reset_index()
    )
    videjais = pa_virzieniem.groupby("atrums_kmh")["paterins_l100km"].mean()
    grupas = df.groupby("atrums_kmh")["paterins_l100km"]
    n = grupas.count()
    std_kluda = grupas.std(ddof=1) / np.sqrt(n)
    return pd.DataFrame(
        {
            "atrums_kmh": videjais.index.values,
            "paterins_l100km": videjais.values,
            "nenoteiktiba": std_kluda.reindex(videjais.index).fillna(0).values,
            "n": n.reindex(videjais.index).values,
        }
    )
