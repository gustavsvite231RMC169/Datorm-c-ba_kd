"""Pārbaudes B lomas paplašinājumiem: vējš, novērtējums, kalibrētais modelis,
praktiskais diapazons, sadalījums, parametru ietekme, rokas aprēķins un datu pārbaude."""
from __future__ import annotations
import numpy as np
import pandas as pd
import pytest

from src import analize, modelis, parbaude

P = dict(gaisa_blivums=1.25, Cd=0.30, A=2.2, Crr=0.012, masa_ar_pasazieriem=1300,
         eta=0.25, P0=7000, degvielas_veids="benzins")


def test_bez_vēja_sakrīt_ar_teoriju():
    v = np.array([30.0, 60.0, 90.0, 120.0])
    assert modelis.paterins_ar_veju(v, P, 0.0) == pytest.approx(modelis.teoretiskais_paterins(v, P))


def test_pretvējš_palielina_ceļavējš_samazina():
    bez = modelis.paterins_ar_veju(90, P, 0.0)
    assert modelis.paterins_ar_veju(90, P, 5.0) > bez > modelis.paterins_ar_veju(90, P, -5.0)


def test_novertet_ideāls_modelis():
    q = np.array([5.0, 5.5, 6.0, 7.0])
    rez = modelis.novertet(q, q)
    assert rez["R2"] == pytest.approx(1.0)
    assert rez["RMSE"] == pytest.approx(0.0)


def test_kalibrētie_parametri_atkārto_pielāgoto_līkni():
    v = np.array([30.0, 50.0, 70.0, 90.0, 110.0])
    popt = (137.0, 2.7, 3.65e-4)
    p_kal = modelis.kalibreti_parametri(popt, P)
    assert modelis.teoretiskais_paterins(v, p_kal) == pytest.approx(modelis.empiriskais_modelis(v, *popt))


def test_praktiskais_diapazons_satur_optimumu():
    fn = lambda v: modelis.empiriskais_modelis(v, 137.0, 2.7, 3.65e-4)
    v_opt, _ = modelis.optimalais_atrums(fn)
    no, lidz = modelis.praktiskais_diapazons(fn, 0.1)
    assert no < v_opt < lidz
    assert fn(no) == pytest.approx(fn(v_opt) + 0.1, abs=0.01)


def test_sadalījuma_summa_ir_līkne():
    popt = (137.0, 2.7, 3.65e-4)
    v = np.array([50.0, 90.0])
    sad = analize.paterina_sadalijums(v, popt)
    assert sum(sad.values()) == pytest.approx(modelis.empiriskais_modelis(v, *popt))


def test_teorijas_nobīde_nulle_ja_dati_ir_teorija():
    v = np.array([30.0, 60.0, 90.0])
    apk = pd.DataFrame({"atrums_kmh": v, "paterins_l100km": modelis.teoretiskais_paterins(v, P)})
    assert analize.teorijas_nobide(apk, P)["nobide_proc"].to_numpy() == pytest.approx(0.0, abs=1e-9)


def test_rokas_aprekins_sakrīt_ar_python():
    r = analize.rokas_aprekins(90, P)
    assert r["F_a"] == pytest.approx(257.8, abs=0.1)
    assert r["F_r"] == pytest.approx(153.0, abs=0.1)
    assert r["Q_kopa"] == pytest.approx(r["Q_python"])


def test_parametru_ietekme_bāze_un_virziens():
    tab = analize.parametru_ietekmes_tabula(P)
    assert tab.loc[0, "izmaina_proc"] == pytest.approx(0.0)
    masa = tab[tab["scenarijs"].str.contains("pasažieri")]["izmaina_proc"].iloc[0]
    assert masa > 0  # smagāks auto patērē vairāk


def _sintetiski_merijumi(troksnis=0.05, seed=0):
    rng = np.random.default_rng(seed)
    rindas = []
    for v in range(30, 120, 10):
        for virz in "AB":
            for _ in range(2):
                q = float(modelis.teoretiskais_paterins(v, P)) + rng.normal(0, troksnis)
                rindas.append({"atrums_kmh": v, "virziens": virz, "paterins_l100km": round(q, 2)})
    return pd.DataFrame(rindas)


def test_efektivais_vejs_atgūst_zināmo_vēju():
    rindas = []
    for v in (60, 90, 110):
        rindas.append({"atrums_kmh": v, "virziens": "A", "paterins_l100km": float(modelis.paterins_ar_veju(v, P, 2.0))})
        rindas.append({"atrums_kmh": v, "virziens": "B", "paterins_l100km": float(modelis.paterins_ar_veju(v, P, -2.0))})
    t = analize.efektivais_vejs(pd.DataFrame(rindas), P)
    assert t["vejs_ms"].to_numpy() == pytest.approx(2.0, rel=1e-6)


def test_parbaude_atrod_ieliktās_kļūdas():
    df = _sintetiski_merijumi(troksnis=0.02).assign(apgr_min=0.0, parnesums=5)
    df["apgr_min"] = df["atrums_kmh"] * 27.6
    df.loc[5, "paterins_l100km"] = 58.0          # aizmirsts komats
    df.loc[10, "apgr_min"] = df.loc[10, "atrums_kmh"] * 34.0  # pārnesums nesakrīt
    rez = parbaude.parbaudit(df, P)
    aizdomigas = set(rez.index[rez["aizdomigs"]])
    assert {5, 10} <= aizdomigas
    # mediāna nemainās no vienas kļūdas, tāpēc citas rindas paliek tīras
    assert aizdomigas == {5, 10}


def test_izslegtas_rindas_un_paraugu_atpazisana():
    df = pd.DataFrame({"atrums_kmh": [50, 50, 60], "virziens": ["A", "B", "A"],
                       "paterins_l100km": [5.0, 5.1, 9.9],
                       "piezimes": ["", None, "IZSLĒGT: nav atiestatīts rādītājs"]})
    izmantot, izslegtie, paraugs = parbaude.atdalit_izslegtos(df)
    assert len(izmantot) == 2 and len(izslegtie) == 1 and not paraugs
    _, _, paraugs = parbaude.atdalit_izslegtos(df.assign(piezimes="PARAUGS"))
    assert paraugs


def test_simulatora_brauciens_skaita_degvielu_pareizi():
    from src.simulators import Brauciens
    b = Brauciens(lambda v: 6.0, cena_eur_l=1.5, atrums_kmh=60)
    b.solis(1.0)                       # 1 stunda pie 60 km/h un 6 l/100 km
    assert b.attalums_km == pytest.approx(60)
    assert b.degviela_l == pytest.approx(3.6)
    assert b.izmaksas_eur == pytest.approx(5.4)
    b.mainit_atrumu(+500)
    assert b.atrums_kmh == 130          # ierobežots līdz V_MAX
