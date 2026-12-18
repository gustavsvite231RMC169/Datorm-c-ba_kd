"""Pārbaudes: modelis sakrīt ar rokas aprēķinu un pielāgošana atgūst zināmus parametrus."""
from __future__ import annotations
import numpy as np
import pytest

from src import modelis

P = dict(gaisa_blivums=1.25, Cd=0.30, A=2.2, Crr=0.012, masa_ar_pasazieriem=1300,
         eta=0.25, P0=7000, degvielas_veids="benzins")


def test_rokas_aprekins_90kmh():
    # v = 25 m/s; F_a = 0.5*1.25*0.66*625 = 257.8 N; F_r = 0.012*1300*9.81 = 153.0 N
    # Q = (410.9)/(0.25*32e6) + 7000/(25*32e6) = 5.137e-5 + 0.875e-5 l/m = 6.01 l/100 km
    assert modelis.teoretiskais_paterins(90, P) == pytest.approx(6.01, abs=0.01)


def test_pielagosana_atgust_parametrus():
    v = np.arange(40, 130, 10, dtype=float)
    q = modelis.teoretiskais_paterins(v, P)
    popt, _ = modelis.pielagot(v, q)
    rez = modelis.interpretet(popt, P)
    assert rez["CdA_efektivais_m2"] == pytest.approx(0.30 * 2.2, rel=1e-3)
    assert rez["Crr_efektivais"] == pytest.approx(0.012, rel=1e-3)
    assert rez["P0_efektiva_W"] == pytest.approx(7000, rel=1e-3)


def test_optimalais_atrums_ir_minimums():
    f = lambda v: modelis.teoretiskais_paterins(v, P)
    v_opt, q_min = modelis.optimalais_atrums(f)
    assert f(v_opt - 5) > q_min and f(v_opt + 5) > q_min
