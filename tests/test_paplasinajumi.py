"""Pārbaudes B lomas paplašinājumiem: vējš, novērtējums, apgriezienu modelis,
bootstrap, parametru ietekme, rokas aprēķins un datu pārbaude."""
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


def test_apgriezienu_modelis_atgūst_parametrus():
    # Sintētiski dati no zināmiem parametriem: P0 = 3000 W, k_n = 2 W/(apgr./min), eta = 0.3
    v = np.repeat([30, 50, 70, 90, 110], 2).astype(float)
    n = v * np.tile([45.0, 34.0], 5)  # divi "pārnesumi" katram ātrumam
    zinamie = {"P0": 3000.0, "k_n": 2.0, "eta": 0.30}
    q = modelis.paterins_apgriezienu_modelis(v, n, zinamie, P)
    rez = modelis.pielagot_apgriezienu_modeli(v, n, q, P)
    assert rez["P0"] == pytest.approx(3000, rel=1e-6)
    assert rez["k_n"] == pytest.approx(2.0, rel=1e-6)
    assert rez["eta"] == pytest.approx(0.30, rel=1e-6)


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


def test_bootstrap_centrs_tuvu_patiesajam_optimumam():
    # Ar 4 mērījumiem katrā ātrumā bootstrap intervāls ir šaurāks par patieso
    # nenoteiktību (zināms metodes ierobežojums), tāpēc pārbaudām centru un izkliedi.
    df = _sintetiski_merijumi()
    v_true, _ = modelis.optimalais_atrums(lambda v: modelis.teoretiskais_paterins(v, P))
    rez = analize.bootstrap_optimalais_atrums(df, n_atkartojumi=200)
    assert abs(rez["videjais"] - v_true) < 2.0
    assert 0 < rez["std"] < 5.0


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
    # rinda 5 tiek atzīmēta arī tās atkārtojuma pārim (rinda 4), citas rindas tīras
    assert aizdomigas <= {4, 5, 10}


def test_izslegtas_rindas_un_paraugu_atpazisana():
    df = pd.DataFrame({"atrums_kmh": [50, 50, 60], "virziens": ["A", "B", "A"],
                       "paterins_l100km": [5.0, 5.1, 9.9],
                       "piezimes": ["", None, "IZSLĒGT: nav atiestatīts rādītājs"]})
    izmantot, izslegtie, paraugs = parbaude.atdalit_izslegtos(df)
    assert len(izmantot) == 2 and len(izslegtie) == 1 and not paraugs
    _, _, paraugs = parbaude.atdalit_izslegtos(df.assign(piezimes="PARAUGS"))
    assert paraugs
