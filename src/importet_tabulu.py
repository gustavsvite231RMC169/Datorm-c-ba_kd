"""Pārvērš aizpildīto Excel tabulu data/merijumu_tabula.xlsx CSV failos,
ko izmanto analīze: data/merijumi.csv, data/apstakli.csv, data/auto_parametri.csv.

Rindas, kurās nav ierakstīts patēriņš, tiek izlaistas.
Palaišana no repozitorija saknes:  python -m src.importet_tabulu
"""
from __future__ import annotations
import pandas as pd

from src.dati import DATI

TABULA = DATI / "merijumu_tabula.xlsx"


def _skaitlis(kolonna: pd.Series) -> pd.Series:
    """Pieņem gan decimālpunktu, gan komatu (7,2 vai 7.2)."""
    return pd.to_numeric(kolonna.astype(str).str.replace(",", ".").str.strip(), errors="coerce")


def _datums(kolonna: pd.Series) -> pd.Series:
    """Datumu pārveido GGGG-MM-DD formātā (pieņem arī DD.MM.GGGG)."""
    def viens(x):
        if pd.isna(x):
            return x
        teksts = str(x).strip()
        iso = len(teksts) >= 10 and teksts[4] == "-"
        d = pd.to_datetime(teksts, errors="coerce", dayfirst=not iso)
        return d.strftime("%Y-%m-%d") if pd.notna(d) else teksts
    return kolonna.map(viens)


def importet(cels=TABULA):
    lapas = pd.read_excel(cels, sheet_name=None, dtype=object)

    m = lapas["Merijumi"]
    for kol in ["atrums_kmh", "distance_km", "paterins_l100km", "apgr_min", "parnesums", "temperatura_C"]:
        m[kol] = _skaitlis(m[kol])
    m["datums"] = _datums(m["datums"])
    m = m[m["paterins_l100km"].notna()]
    m.to_csv(DATI / "merijumi.csv", index=False)

    a = lapas["Apstakli"].dropna(how="all")
    a = a[a.drop(columns="brauciens_id").notna().any(axis=1)]
    if "datums" in a:
        a["datums"] = _datums(a["datums"])
    a.to_csv(DATI / "apstakli.csv", index=False)

    lapas["Auto"].to_csv(DATI / "auto_parametri.csv", index=False)
    print(f"Importētas {len(m)} mērījumu rindas un {len(a)} brauciena apstākļu rindas.")


if __name__ == "__main__":
    importet()
