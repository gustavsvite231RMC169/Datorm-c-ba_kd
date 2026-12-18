"""Papildu analīze (B loma): parametru ietekme, patēriņa sadalījums,
teorijas nobīde, rokas aprēķins un vēja novērtējums.

Funkcijas izmanto tikai src/dati.py un src/modelis.py līguma funkcijas.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

from src import dati, modelis

# Scenāriji parametru izpētei. Izmaiņas ir tipiski literatūras novērtējumi,
# tie ir pieņēmumi, nevis mērījumi (jāmin ziņojumā).
SCENARIJI = {
    "Bāze (kalibrēts pēc mērījumiem)": {},
    "+2 pasažieri un bagāža (+200 kg)": {"masa_ar_pasazieriem": +200},
    "Jumta kaste ($C_d A$ +20 %)": {"Cd": 1.20},
    "Zems riepu spiediens ($C_{rr}$ +20 %)": {"Crr": 1.20},
    "Pretvējš 5 m/s": {"vejs_ms": +5.0},
    "Ceļavējš 5 m/s": {"vejs_ms": -5.0},
}


def _scenarija_parametri(p: dict, izmainas: dict):
    """Atgriež (jaunie parametri, vējš m/s). Masu pieskaita, koeficientus reizina."""
    q = dict(p)
    vejs = 0.0
    for nos, val in izmainas.items():
        if nos == "vejs_ms":
            vejs = val
        elif nos == "masa_ar_pasazieriem":
            q[nos] = p[nos] + val
        else:
            q[nos] = p[nos] * val
    return q, vejs


def parametru_ietekme(p: dict, v_kmh, scenariji: dict = SCENARIJI) -> dict:
    """Katram scenārijam aprēķina teorētisko patēriņa līkni Q(v), l/100 km."""
    rez = {}
    for nos, izm in scenariji.items():
        q, vejs = _scenarija_parametri(p, izm)
        rez[nos] = modelis.paterins_ar_veju(v_kmh, q, vejs)
    return rez


def parametru_ietekmes_tabula(p: dict, scenariji: dict = SCENARIJI, atrums_kmh=90) -> pd.DataFrame:
    """Tabula ziņojumam: patēriņš pie dotā ātruma, izmaiņa pret bāzi un optimālais ātrums."""
    rindas = []
    bazes_q = None
    for nos, izm in scenariji.items():
        q, vejs = _scenarija_parametri(p, izm)
        q_v = float(modelis.paterins_ar_veju(atrums_kmh, q, vejs))
        v_opt, q_min = modelis.optimalais_atrums(lambda v: modelis.paterins_ar_veju(v, q, vejs))
        bazes_q = q_v if bazes_q is None else bazes_q
        rindas.append({
            "scenarijs": nos,
            f"Q_{atrums_kmh}": q_v,
            "izmaina_proc": 100 * (q_v / bazes_q - 1),
            "v_opt": v_opt,
            "Q_min": q_min,
        })
    return pd.DataFrame(rindas)


def paterina_sadalijums(v_kmh, popt) -> dict:
    """Pielāgotā modeļa locekļi: kur aiziet degviela katrā ātrumā, l/100 km.

    a/v ir iekšējie zudumi (dzinēja berze, palīgierīces), b ir rites
    pretestība, c·v² ir gaisa pretestība. Summa ir pielāgotā līkne.
    """
    a, b, c = popt
    v = np.asarray(v_kmh, dtype=float)
    return {"Iekšējie zudumi a/v": a / v, "Rites pretestība b": np.full_like(v, b),
            "Gaisa pretestība c·v²": c * v**2}


def teorijas_nobide(apkopots, p: dict) -> pd.DataFrame:
    """Par cik procentiem izmērītais patēriņš pārsniedz teorētisko katrā ātrumā."""
    q_t = modelis.teoretiskais_paterins(apkopots["atrums_kmh"], p)
    return pd.DataFrame({"atrums_kmh": apkopots["atrums_kmh"],
                         "nobide_proc": 100 * (apkopots["paterins_l100km"].to_numpy() / q_t - 1)})


def rokas_aprekins(v_kmh: float, p: dict) -> dict:
    """Starprezultāti vienam ātrumam, lai Python rezultātu var pārbaudīt ar kalkulatoru."""
    E = modelis.ENERGIJAS_BLIVUMS.get(p.get("degvielas_veids", "benzins"), 32e6)
    v = v_kmh / 3.6
    f_a = 0.5 * p["gaisa_blivums"] * p["Cd"] * p["A"] * v**2
    f_r = p["Crr"] * p["masa_ar_pasazieriem"] * modelis.G
    q_pret = (f_a + f_r) / (p["eta"] * E) * 1e5
    q_tuksg = p["P0"] / (v * E) * 1e5
    return {
        "v_ms": v, "F_a": f_a, "F_r": f_r, "P_pret_kW": (f_a + f_r) * v / 1000,
        "Q_pretestiba": q_pret, "Q_tukšgaita": q_tuksg, "Q_kopa": q_pret + q_tuksg,
        "Q_python": float(modelis.teoretiskais_paterins(v_kmh, p)),
    }


def virzienu_starpiba(df: pd.DataFrame) -> pd.DataFrame:
    """Katram ātrumam vidējais patēriņš virzienā A un B un to starpība."""
    t = df.pivot_table(index="atrums_kmh", columns="virziens", values="paterins_l100km", aggfunc="mean")
    t["starpiba_AB"] = t.get("A") - t.get("B")
    return t.reset_index()


def efektivais_vejs(df: pd.DataFrame, p: dict) -> pd.DataFrame:
    """Novērtē efektīvo vēju (kopā ar ceļa slīpumu) no A un B virziena starpības.

    Ja virzienā A ir pretvējš w, bet B ceļavējš, tad
        Q_A − Q_B ≈ 2·ρ·C_d·A·v·w / (η·E) · 10⁵,
    no kurienes w = (Q_A − Q_B)·η·E / (2·ρ·C_d·A·v·10⁵).
    Pozitīvs w nozīmē pretvēju virzienā A.
    """
    E = modelis.ENERGIJAS_BLIVUMS.get(p.get("degvielas_veids", "benzins"), 32e6)
    t = virzienu_starpiba(df)
    v = t["atrums_kmh"] / 3.6
    t["vejs_ms"] = t["starpiba_AB"] * p["eta"] * E / (2 * p["gaisa_blivums"] * p["Cd"] * p["A"] * v * 1e5)
    return t
