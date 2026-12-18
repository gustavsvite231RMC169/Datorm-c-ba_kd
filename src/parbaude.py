"""Mērījumu ticamības pārbaude pirms analīzes.

Trīs vienkārši noteikumi:
  1. neticama vērtība: patēriņš ir mazāks par pusi vai lielāks par divreiz
     teorētisko (tā noķer aizmirstu komatu, sajauktas kolonnas);
  2. atšķiras no pārējiem: patēriņš atšķiras no tā paša ātruma visu mērījumu
     mediānas vairāk par 0,5 l/100 km (tā noķer neatiestatītu brauciena datoru);
  3. apgriezieni neatbilst pārnesumam: katram pārnesumam no pašiem datiem
     nosaka mediāno attiecību apgr./min uz km/h, un rinda ir aizdomīga, ja tā
     atšķiras vairāk par 10 %.
Teorētiskais modelis izmanto pieņemtus parametrus un var kļūdīties par 20-40 %,
tāpēc ar to salīdzinām tikai ļoti platā joslā. Precīzāko salīdzinājumu dod
paši dati (mediāna).
Pilnības pārbaude: vai katram ātrumam ir abi virzieni un vismaz 2 mērījumi.

Palaišana no repozitorija saknes:  python -m src.parbaude
"""
from __future__ import annotations
import sys

import numpy as np
import pandas as pd

from src import dati, modelis


def atdalit_izslegtos(df: pd.DataFrame):
    """Atdala rindas, kuru piezīmēs ir "IZSLĒGT", un atpazīst paraugdatus.

    Kļūdainu mērījumu, ko nevar izlabot, nedzēš, bet tabulas piezīmēs atzīmē
    "IZSLĒGT: iemesls". Tā rinda paliek datos, bet analīzē netiek izmantota.

    Atgriež (izmantojamie mērījumi, izslēgtās rindas, vai piezīmēs ir PARAUGS/SINTĒTISKI).
    """
    piez = df.get("piezimes", pd.Series("", index=df.index)).fillna("").astype(str)
    izsl = piez.str.contains("IZSLĒGT|IZSLEGT", case=False, regex=True)
    paraugs = bool(piez.str.contains("PARAUGS|SINTĒTISKI", case=False, regex=True).any())
    return df[~izsl].reset_index(drop=True), df[izsl], paraugs


def parbaudit(df: pd.DataFrame, p: dict, apaksa=0.5, augsa=2.0,
              apgr_pielaide=0.10, mediana_robeza=0.5) -> pd.DataFrame:
    """Atgriež mērījumu tabulas kopiju ar kolonnām 'problemas' (teksts) un 'aizdomigs' (bool)."""
    d = df.copy()
    problemas = [[] for _ in range(len(d))]

    # 1. Neticamas vērtības (plata josla ap teoriju)
    q_mod = modelis.teoretiskais_paterins(d["atrums_kmh"], p)
    d["Q_modelis"] = q_mod
    for i, (q, qm) in enumerate(zip(d["paterins_l100km"], q_mod)):
        if pd.isna(q):
            problemas[i].append("nav patēriņa")
        elif q < apaksa * qm:
            problemas[i].append(f"patēriņš {q:g} neticami zems (teorija {qm:.1f})")
        elif q > augsa * qm:
            problemas[i].append(f"patēriņš {q:g} neticami augsts (teorija {qm:.1f})")

    # 2. Apgriezieni pret pārnesumu (attiecība no pašiem datiem, mediāna ir noturīga pret kļūdām)
    if {"apgr_min", "parnesums"} <= set(d.columns) and d["apgr_min"].notna().any():
        attieciba = d["apgr_min"] / d["atrums_kmh"]
        mediana = attieciba.groupby(d["parnesums"]).transform("median")
        novirze = (attieciba / mediana - 1).abs()
        for i in np.flatnonzero(novirze.to_numpy() > apgr_pielaide):
            problemas[i].append(
                f"apgriezieni {d['apgr_min'].iloc[i]:g} neatbilst {d['parnesums'].iloc[i]:g}. pārnesumam"
            )

    # 3. Novirze no tā paša ātruma mediānas (mediāna nemainās no vienas kļūdainas vērtības)
    mediana_q = d.groupby("atrums_kmh")["paterins_l100km"].transform("median")
    novirze_q = (d["paterins_l100km"] - mediana_q).abs()
    for i in np.flatnonzero(novirze_q.to_numpy() > mediana_robeza):
        problemas[i].append(
            f"patēriņš {d['paterins_l100km'].iloc[i]:g} atšķiras no šī ātruma mediānas {mediana_q.iloc[i]:g}"
        )

    d["problemas"] = ["; ".join(pr) for pr in problemas]
    d["aizdomigs"] = d["problemas"] != ""
    return d


def pilnibas_bridinajumi(df: pd.DataFrame) -> list[str]:
    """Pārbauda, vai katram ātrumam ir abi virzieni un vismaz 2 mērījumi."""
    bridinajumi = []
    for v, g in df.groupby("atrums_kmh"):
        virzieni = set(g["virziens"].dropna())
        if virzieni != {"A", "B"}:
            bridinajumi.append(f"{v:g} km/h: trūkst virziena {sorted({'A', 'B'} - virzieni)}")
        if g["paterins_l100km"].notna().sum() < 2:
            bridinajumi.append(f"{v:g} km/h: mazāk par 2 mērījumiem")
    if "distance_km" in df and (df["distance_km"] < 2).any():
        bridinajumi.append("dažiem posmiem distance < 2 km, brauciena datora nenoteiktība būs lielāka")
    return bridinajumi


def main() -> int:
    p = dati.nolasit_auto_parametrus()
    visi = dati.nolasit_merijumus()
    # CSV rindu numuri attiecas uz visiem datiem, tāpēc tos saglabājam pirms izslēgšanas
    visi = visi.assign(_csv_rinda=visi.index + 2)
    df, izslegtie, _ = atdalit_izslegtos(visi)
    for _, r in izslegtie.iterrows():
        print(f"Izslēgta (CSV rinda {r['_csv_rinda']}): {r['atrums_kmh']:g} km/h {r['virziens']}: {r['piezimes']}")
    rez = parbaudit(df, p)
    print(f"Pārbaudītas {len(rez)} rindas.")
    for b in pilnibas_bridinajumi(df):
        print("BRĪDINĀJUMS:", b)
    aizd = rez[rez["aizdomigs"]]
    if aizd.empty:
        print("Aizdomīgu rindu nav. Var palaist: python -m src.galvenais")
        return 0
    print(f"\nAizdomīgas rindas: {len(aizd)}. Pārbaudi tās tabulā, izlabo vai atzīmē piezīmēs 'IZSLĒGT: iemesls':")
    for _, r in aizd.iterrows():
        print(f"  CSV rinda {r['_csv_rinda']}: {r['atrums_kmh']:g} km/h {r['virziens']}: {r['problemas']}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
