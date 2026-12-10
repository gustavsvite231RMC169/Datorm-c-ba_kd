"""Rezultātu eksports: JSON (mašīnlasāms) un LaTeX faili ziņojumam.

Ziņojums report/zinojums.tex visus skaitļus ņem no report/generets/, tāpēc pēc
jauniem mērījumiem pietiek palaist `python -m src.galvenais` un ziņojums ir aktuāls.
Grafiku PDF faili tiek nokopēti uz report/atteli/, lai report/ mapi var
augšupielādēt Overleaf kā vienu veselu.
"""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

SAKNE = Path(__file__).resolve().parent.parent
REZULTATI = SAKNE / "results"
GENERETS = SAKNE / "report" / "generets"
ATTELI = SAKNE / "report" / "atteli"


def _num(x, cipari=1):
    """Skaitlis LaTeX siunitx formātā (decimālkomats tiek iestatīts ziņojuma preambulā)."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return r"\textbf{??}"
    return rf"\num{{{x:.{cipari}f}}}"


def _num_sci(x, cipari=3):
    return rf"\num{{{x:.{cipari}g}}}"


def _latex_teksts(s: str) -> str:
    """Pārvērš scenāriju nosaukumus LaTeX drošā tekstā."""
    # Nosaukumos formulas jau ir $...$ (der gan Matplotlib, gan LaTeX), jāaizsargā tikai % un &
    aizstat = {"%": r"\%", "&": r"\&"}
    for k, v in aizstat.items():
        s = s.replace(k, v)
    return s


def json_rezultati(rez: dict, cels: Path = REZULTATI / "rezultati.json"):
    """Saglabā skaitliskos rezultātus JSON failā (masīvus izlaiž)."""
    def tirs(o):
        if isinstance(o, dict):
            return {k: tirs(v) for k, v in o.items() if not isinstance(v, (np.ndarray, pd.DataFrame))}
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, (list, tuple)):
            return [tirs(v) for v in o]
        return o
    cels.parent.mkdir(parents=True, exist_ok=True)
    cels.write_text(json.dumps(tirs(rez), ensure_ascii=False, indent=2), encoding="utf-8")
    return cels


def latex_makro(rez: dict, cels: Path = GENERETS / "rezultati.tex"):
    """Uzraksta LaTeX makro ar visiem ziņojumā izmantotajiem skaitļiem."""
    p, pl, ap, bs, rk = rez["parametri"], rez["pielagosana"], rez["apgr_modelis"], rez["bootstrap"], rez["rokas"]
    rindas = [
        "% ĢENERĒTS AUTOMĀTISKI ar `python -m src.galvenais`. Nelabot ar roku.",
        r"\newif\ifparaugdati",
        r"\paraugdatitrue" if rez["paraugdati"] else r"\paraugdatifalse",
        r"\newif\ifapgrmodelis",
        r"\apgrmodelistrue" if ap else r"\apgrmodelisfalse",
        rf"\newcommand{{\merijumuSkaits}}{{{rez['merijumu_skaits']}}}",
        rf"\newcommand{{\atrumuSkaits}}{{{rez['atrumu_skaits']}}}",
        rf"\newcommand{{\aizdomiguSkaits}}{{{rez['aizdomigas_rindas']}}}",
        rf"\newcommand{{\aizdomiguAtlikusas}}{{{rez['aizdomigas_atlikusas']}}}",
        rf"\newcommand{{\izslegtoSkaits}}{{{rez['izslegtas_rindas']}}}",
        rf"\newcommand{{\atrumsMin}}{{{rez['atrums_min']:g}}}",
        rf"\newcommand{{\atrumsMax}}{{{rez['atrums_max']:g}}}",
        # auto parametri
        rf"\newcommand{{\autoMasa}}{{{_num(p['masa_ar_pasazieriem'], 0)}}}",
        rf"\newcommand{{\autoCd}}{{{_num(p['Cd'], 2)}}}",
        rf"\newcommand{{\autoA}}{{{_num(p['A'], 2)}}}",
        rf"\newcommand{{\autoCrr}}{{{_num(p['Crr'], 3)}}}",
        rf"\newcommand{{\autoEta}}{{{_num(p['eta'], 2)}}}",
        rf"\newcommand{{\autoPnul}}{{{_num(p['P0'], 0)}}}",
        rf"\newcommand{{\autoRho}}{{{_num(p['gaisa_blivums'], 2)}}}",
        rf"\newcommand{{\degvCena}}{{{_num(p['degvielas_cena'], 2)}}}",
        # pielāgošana
        rf"\newcommand{{\koefA}}{{{_num(pl['a'], 1)}}}", rf"\newcommand{{\koefAerr}}{{{_num(pl['a_err'], 1)}}}",
        rf"\newcommand{{\koefB}}{{{_num(pl['b'], 2)}}}", rf"\newcommand{{\koefBerr}}{{{_num(pl['b_err'], 2)}}}",
        rf"\newcommand{{\koefC}}{{{_num_sci(pl['c'])}}}", rf"\newcommand{{\koefCerr}}{{{_num_sci(pl['c_err'], 2)}}}",
        rf"\newcommand{{\CdAef}}{{{_num(pl['CdA_efektivais_m2'], 2)}}}",
        rf"\newcommand{{\Crref}}{{{_num(pl['Crr_efektivais'], 4)}}}",
        rf"\newcommand{{\Pnulef}}{{{_num(pl['P0_efektiva_W'], 0)}}}",
        rf"\newcommand{{\RkvPiel}}{{{_num(pl['R2'], 3)}}}", rf"\newcommand{{\RMSEPiel}}{{{_num(pl['RMSE'], 2)}}}",
        rf"\newcommand{{\RkvTeor}}{{{_num(pl['R2_teor'], 3)}}}", rf"\newcommand{{\RMSETeor}}{{{_num(pl['RMSE_teor'], 2)}}}",
        # optimālais ātrums
        rf"\newcommand{{\vOpt}}{{{_num(rez['v_opt'], 0)}}}",
        rf"\newcommand{{\qMin}}{{{_num(rez['q_min'], 2)}}}",
        rf"\newcommand{{\vOptLo}}{{{_num(bs['p2_5'], 0)}}}",
        rf"\newcommand{{\vOptHi}}{{{_num(bs['p97_5'], 0)}}}",
        rf"\newcommand{{\vOptStd}}{{{_num(bs['std'], 1)}}}",
        rf"\newcommand{{\bootN}}{{{bs['n']}}}",
        rf"\newcommand{{\vOptTeor}}{{{_num(rez['v_opt_teor'], 0)}}}",
        # izmaksas
        rf"\newcommand{{\marsruts}}{{{rez['izmaksas']['marsruts']}}}",
        rf"\newcommand{{\attalums}}{{{rez['izmaksas']['attalums_km']}}}",
        rf"\newcommand{{\izmLenais}}{{{rez['izmaksas']['v_lenais']:g}}}",
        rf"\newcommand{{\izmAtrais}}{{{rez['izmaksas']['v_atrais']:g}}}",
        rf"\newcommand{{\izmStarpEUR}}{{{_num(rez['izmaksas']['starpiba_eur'], 2)}}}",
        rf"\newcommand{{\izmStarpMin}}{{{_num(rez['izmaksas']['starpiba_min'], 0)}}}",
        rf"\newcommand{{\stundasCena}}{{{_num(rez['izmaksas']['eur_par_stundu'], 2)}}}",
        # rokas aprēķins
        rf"\newcommand{{\rokasV}}{{{rk['v_kmh']:g}}}",
        rf"\newcommand{{\rokasVms}}{{{_num(rk['v_ms'], 2)}}}",
        rf"\newcommand{{\rokasFa}}{{{_num(rk['F_a'], 1)}}}",
        rf"\newcommand{{\rokasFr}}{{{_num(rk['F_r'], 1)}}}",
        rf"\newcommand{{\rokasQpret}}{{{_num(rk['Q_pretestiba'], 2)}}}",
        rf"\newcommand{{\rokasQtuksg}}{{{_num(rk['Q_tukšgaita'], 2)}}}",
        rf"\newcommand{{\rokasQ}}{{{_num(rk['Q_kopa'], 2)}}}",
        rf"\newcommand{{\rokasQpy}}{{{_num(rk['Q_python'], 4)}}}",
        # vējš
        rf"\newcommand{{\vejsMed}}{{{_num(rez['vejs_mediana'], 1)}}}",
    ]
    if ap:
        k = ap["koef"]
        rindas += [
            rf"\newcommand{{\apgrPnul}}{{{_num(k['P0'], 0)}}}", rf"\newcommand{{\apgrPnulErr}}{{{_num(k['P0_std'], 0)}}}",
            rf"\newcommand{{\apgrKn}}{{{_num(k['k_n'], 2)}}}", rf"\newcommand{{\apgrKnErr}}{{{_num(k['k_n_std'], 2)}}}",
            rf"\newcommand{{\apgrEta}}{{{_num(k['eta'], 3)}}}", rf"\newcommand{{\apgrEtaErr}}{{{_num(k['eta_std'], 3)}}}",
            rf"\newcommand{{\apgrRMSE}}{{{_num(ap['novertejums_apgr']['RMSE'], 2)}}}",
            rf"\newcommand{{\klasRMSE}}{{{_num(ap['novertejums_klasiskais']['RMSE'], 2)}}}",
        ]
    GENERETS.mkdir(parents=True, exist_ok=True)
    cels.write_text("\n".join(rindas) + "\n", encoding="utf-8")
    return cels


def latex_tabulas(apkopots: pd.DataFrame, popt, merijumi: pd.DataFrame, ietekme: pd.DataFrame,
                  izmaksas: pd.DataFrame, modelis_fn):
    """Uzraksta tabulu fragmentus (bez \\begin{table}, to dara ziņojums)."""
    GENERETS.mkdir(parents=True, exist_ok=True)

    r = []
    for _, x in apkopots.iterrows():
        qm = float(modelis_fn(x["atrums_kmh"], *popt))
        r.append(f"{x['atrums_kmh']:.0f} & {_num(x['paterins_l100km'], 2)} & {_num(x['nenoteiktiba'], 2)} & "
                 f"{int(x['n'])} & {_num(qm, 2)} & {_num(x['paterins_l100km'] - qm, 2)} \\\\")
    (GENERETS / "apkopojums.tex").write_text("\n".join(r) + "\n", encoding="utf-8")

    r = []
    for _, x in merijumi.iterrows():
        apgr = "" if pd.isna(x.get("apgr_min")) else f"{x['apgr_min']:.0f}"
        parn = "" if pd.isna(x.get("parnesums")) else f"{x['parnesums']:.0f}"
        temp = "" if pd.isna(x.get("temperatura_C")) else _num(x["temperatura_C"], 1)
        izsl = "IZSLĒGT" in str(x.get("piezimes", "")).upper() or "IZSLEGT" in str(x.get("piezimes", "")).upper()
        r.append(f"{x['brauciens_id']}{'$^*$' if izsl else ''} & {x['atrums_kmh']:.0f} & {x['virziens']} & {_num(x['distance_km'], 1)} & "
                 f"{_num(x['paterins_l100km'], 1)} & {apgr} & {parn} & {temp} \\\\")
    (GENERETS / "merijumi.tex").write_text("\n".join(r) + "\n", encoding="utf-8")

    r = []
    kol = [c for c in ietekme.columns if c.startswith("Q_")][0]
    for _, x in ietekme.iterrows():
        r.append(f"{_latex_teksts(x['scenarijs'])} & {_num(x[kol], 2)} & {_num(x['izmaina_proc'], 1)} & "
                 f"{_num(x['v_opt'], 0)} \\\\")
    (GENERETS / "parametru_ietekme.tex").write_text("\n".join(r) + "\n", encoding="utf-8")

    r = []
    for _, x in izmaksas.iterrows():
        r.append(f"{x['atrums_kmh']:.0f} & {_num(x['litri'], 1)} & {_num(x['eur'], 2)} & {_num(x['laiks_min'], 0)} \\\\")
    (GENERETS / "izmaksas.tex").write_text("\n".join(r) + "\n", encoding="utf-8")


def kopet_attelus():
    """Nokopē grafiku PDF failus uz report/atteli/ (Overleaf vajag visu vienā mapē)."""
    ATTELI.mkdir(parents=True, exist_ok=True)
    for f in (REZULTATI / "plots").glob("*.pdf"):
        shutil.copy2(f, ATTELI / f.name)
    for f in (REZULTATI / "plots").glob("animacija_kadrs.png"):
        shutil.copy2(f, ATTELI / f.name)
