"""Papildu analīze (B loma): optimālā ātruma nenoteiktība, parametru ietekme,
rokas aprēķins, vēja novērtējums un apgriezienu modeļa salīdzinājums.

Funkcijas izmanto tikai src/dati.py un src/modelis.py līguma funkcijas.
"""
import numpy as np
import pandas as pd

from src import dati, modelis

# Scenāriji parametru izpētei. Izmaiņas ir tipiski literatūras novērtējumi,
# tie ir pieņēmumi, nevis mērījumi (jāmin ziņojumā).
SCENARIJI = {
    "Bāze (pašreizējie parametri)": {},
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


def bootstrap_optimalais_atrums(df: pd.DataFrame, n_atkartojumi=1000, seed=1) -> dict:
    """Optimālā ātruma nenoteiktība ar bootstrap metodi.

    Katrā atkārtojumā katram ātrumam no tā mērījumiem izvēlas tikpat daudz rindu
    ar atlikšanu, no jauna apkopo, pielāgo modeli un atrod optimālo ātrumu.
    Izkliede starp atkārtojumiem parāda, cik stabils ir rezultāts.

    Ierobežojums: ja katrā ātrumā ir tikai 2-4 mērījumi, bootstrap nenoteiktību
    novērtē par zemu (izlasē nevar parādīties vērtības, kuru tajā nav). Ziņojumā
    intervālu jāsauc par apakšējo novērtējumu.
    """
    rng = np.random.default_rng(seed)
    grupas = [g for _, g in df.groupby("atrums_kmh")]
    paraugi = []
    for _ in range(n_atkartojumi):
        izlase = pd.concat(
            [g.iloc[rng.integers(0, len(g), len(g))] for g in grupas], ignore_index=True
        )
        apk = dati.apkopot_pa_atrumiem(izlase)
        try:
            popt, _ = modelis.pielagot(apk["atrums_kmh"], apk["paterins_l100km"])
        except RuntimeError:  # curve_fit dažreiz nekonverģē, šādu izlasi izlaižam
            continue
        v_opt, _ = modelis.optimalais_atrums(lambda v: modelis.empiriskais_modelis(v, *popt))
        paraugi.append(v_opt)
    paraugi = np.array(paraugi)
    return {
        "videjais": float(np.mean(paraugi)),
        "std": float(np.std(paraugi, ddof=1)),
        "p2_5": float(np.percentile(paraugi, 2.5)),
        "p97_5": float(np.percentile(paraugi, 97.5)),
        "n": int(len(paraugi)),
        "paraugi": paraugi,
    }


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


def apgriezienu_modelis(df: pd.DataFrame, p: dict, popt) -> dict | None:
    """Salīdzina klasisko modeli ar apgriezienu modeli uz atsevišķiem mērījumiem.

    Atgriež None, ja datos nav apgriezienu.
    """
    d = df.dropna(subset=["apgr_min", "paterins_l100km"])
    if len(d) < 4 or d["apgr_min"].nunique() < 3:
        return None
    koef = modelis.pielagot_apgriezienu_modeli(d["atrums_kmh"], d["apgr_min"], d["paterins_l100km"], p)
    q_n = modelis.paterins_apgriezienu_modelis(d["atrums_kmh"], d["apgr_min"], koef, p)
    q_klas = modelis.empiriskais_modelis(d["atrums_kmh"], *popt)
    return {
        "koef": koef,
        "q_merits": d["paterins_l100km"].to_numpy(dtype=float),
        "q_apgr": np.asarray(q_n, dtype=float),
        "q_klasiskais": np.asarray(q_klas, dtype=float),
        "parnesums": d["parnesums"].to_numpy() if "parnesums" in d else None,
        "novertejums_apgr": modelis.novertet(d["paterins_l100km"], q_n),
        "novertejums_klasiskais": modelis.novertet(d["paterins_l100km"], q_klas),
    }
