"""Fizikālais degvielas patēriņa modelis, tā pielāgošana un izmaksu kalkulators.

Patēriņš uz attālumu:
    Q(v) = (F_a + F_r) / (eta * E) + P0 / (v * E)
    F_a = 1/2 * rho * Cd * A * v^2      (gaisa pretestība)
    F_r = Crr * m * g                    (rites pretestība)
    P0 = tukšgaitas patēriņa (degvielas) jauda, W
    E  = degvielas enerģijas blīvums, J/l
Tas ir formā Q(v) = a/v + b + c*v^2.
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import curve_fit, minimize_scalar

G = 9.81  # m/s^2
ENERGIJAS_BLIVUMS = {"benzins": 32e6, "dizelis": 36e6}  # J/l
M_UZ_100KM = 1e5  # l/m -> l/100 km


def kmh_uz_ms(v_kmh):
    return np.asarray(v_kmh, dtype=float) / 3.6


def pretestibas_speki(v_kmh, p: dict):
    """Atgriež (F_gaisa, F_rites) ņūtonos dotajam ātrumam."""
    v = kmh_uz_ms(v_kmh)
    f_gaisa = 0.5 * p["gaisa_blivums"] * p["Cd"] * p["A"] * v**2
    f_rites = p["Crr"] * p["masa_ar_pasazieriem"] * G * np.ones_like(v)
    return f_gaisa, f_rites


def teoretiskais_paterins(v_kmh, p: dict):
    """Teorētiskais patēriņš l/100 km no auto parametriem."""
    E = ENERGIJAS_BLIVUMS.get(p.get("degvielas_veids", "benzins"), 32e6)
    f_gaisa, f_rites = pretestibas_speki(v_kmh, p)
    v = kmh_uz_ms(v_kmh)
    q_l_uz_m = (f_gaisa + f_rites) / (p["eta"] * E) + p["P0"] / (v * E)
    return q_l_uz_m * M_UZ_100KM


def empiriskais_modelis(v_kmh, a, b, c):
    """Q(v) = a/v + b + c*v^2, v km/h, Q l/100 km."""
    v_kmh = np.asarray(v_kmh, dtype=float)
    return a / v_kmh + b + c * v_kmh**2


def pielagot(v_kmh, q, sigma=None):
    """Pielāgo empīrisko modeli mērījumiem ar curve_fit.

    Atgriež (parametri [a, b, c], to standartnovirzes).
    """
    # Kļūdas izmanto kā svarus tikai tad, ja tās zināmas visiem punktiem
    if sigma is not None:
        sigma = np.asarray(sigma, dtype=float)
        if np.any(sigma <= 0):
            sigma = None
    p0 = [50.0, 3.0, 3e-4]
    popt, pcov = curve_fit(
        empiriskais_modelis, v_kmh, q, p0=p0, sigma=sigma, absolute_sigma=sigma is not None
    )
    return popt, np.sqrt(np.diag(pcov))


def interpretet(popt, p: dict) -> dict:
    """Pārvērš pielāgotos a, b, c fizikālos lielumos, pieņemot eta no p.

    c = 1/2 rho CdA / (eta E) * 1e5 / 3.6^2   ->  efektīvais Cd*A
    b = Crr m g / (eta E) * 1e5               ->  efektīvais Crr
    a = P0 / E * 1e5 * 3.6                    ->  efektīvā P0
    """
    a, b, c = popt
    E = ENERGIJAS_BLIVUMS.get(p.get("degvielas_veids", "benzins"), 32e6)
    eta = p["eta"]
    cda = c * 3.6**2 / M_UZ_100KM * 2 * eta * E / p["gaisa_blivums"]
    crr = b / M_UZ_100KM * eta * E / (p["masa_ar_pasazieriem"] * G)
    p0 = a / (3.6 * M_UZ_100KM) * E
    return {"CdA_efektivais_m2": cda, "Crr_efektivais": crr, "P0_efektiva_W": p0}


def optimalais_atrums(funkcija, robezas=(30, 130)):
    """Atrod ātrumu (km/h) ar minimālo patēriņu ar minimize_scalar."""
    rez = minimize_scalar(funkcija, bounds=robezas, method="bounded")
    return rez.x, rez.fun


def brauciena_izmaksas(v_kmh, attalums_km, paterins_fn, cena_eur_l):
    """Atgriež (degviela l, izmaksas EUR, laiks h) maršrutam pie ātruma v."""
    q = paterins_fn(v_kmh)
    litri = q * attalums_km / 100
    return litri, litri * cena_eur_l, attalums_km / np.asarray(v_kmh, dtype=float)


# ---------------------------------------------------------------------------
# Paplašinājumi (B loma): vējš, modeļa novērtējums, kalibrētais modelis, diapazons
# ---------------------------------------------------------------------------

def paterins_ar_veju(v_kmh, p: dict, vejs_ms=0.0):
    """Teorētiskais patēriņš l/100 km ar pretvēju (vejs_ms > 0) vai ceļavēju (vejs_ms < 0).

    Gaisa pretestību nosaka auto ātrums attiecībā pret gaisu (v + w), bet
    patēriņu uz attālumu joprojām dala ar ātrumu pret zemi v. Pie w = 0
    rezultāts sakrīt ar teoretiskais_paterins().
    """
    E = ENERGIJAS_BLIVUMS.get(p.get("degvielas_veids", "benzins"), 32e6)
    v = kmh_uz_ms(v_kmh)
    v_gaiss = v + vejs_ms
    # v·|v| saglabā zīmi: stiprs ceļavējš var gaisa pretestību padarīt par dzinējspēku
    f_gaisa = 0.5 * p["gaisa_blivums"] * p["Cd"] * p["A"] * v_gaiss * np.abs(v_gaiss)
    f_rites = p["Crr"] * p["masa_ar_pasazieriem"] * G
    return ((f_gaisa + f_rites) / (p["eta"] * E) + p["P0"] / (v * E)) * M_UZ_100KM


def novertet(q_merits, q_modelis) -> dict:
    """Cik labi modelis apraksta mērījumus.

    Atgriež R² (1 = ideāli), RMSE un lielāko absolūto novirzi, visus l/100 km.
    """
    q_merits = np.asarray(q_merits, dtype=float)
    atlikumi = q_merits - np.asarray(q_modelis, dtype=float)
    ss_res = np.sum(atlikumi**2)
    ss_tot = np.sum((q_merits - q_merits.mean()) ** 2)
    return {
        "R2": 1 - ss_res / ss_tot if ss_tot > 0 else float("nan"),
        "RMSE": float(np.sqrt(np.mean(atlikumi**2))),
        "max_novirze": float(np.max(np.abs(atlikumi))),
    }


def kalibreti_parametri(popt, p: dict) -> dict:
    """Auto parametri, kas pielāgoti mērījumiem.

    Aizstāj C_d, C_rr un P0 ar efektīvajām vērtībām no interpretet(), tāpēc
    teoretiskais_paterins(v, kalibreti_parametri(popt, p)) sakrīt ar pielāgoto
    līkni a/v + b + c·v². Uz šī modeļa var droši pētīt parametru ietekmi:
    tas sākas no mērījumiem, nevis no pieņēmumiem.
    """
    ef = interpretet(popt, p)
    q = dict(p)
    q["Cd"] = ef["CdA_efektivais_m2"] / p["A"]
    q["Crr"] = ef["Crr_efektivais"]
    q["P0"] = ef["P0_efektiva_W"]
    return q


def praktiskais_diapazons(funkcija, pielaide=0.1, robezas=(30, 130)):
    """Ātrumu diapazons, kurā patēriņš ir ne vairāk kā par `pielaide` lielāks par minimumu.

    Pielaide 0,1 l/100 km ir brauciena datora izšķirtspēja: patēriņa atšķirību
    šajā diapazonā ar mūsu mērinstrumentu nevar pat ieraudzīt.
    Atgriež (v_no, v_lidz) km/h.
    """
    v_opt, q_min = optimalais_atrums(funkcija, robezas)
    v = np.linspace(robezas[0], robezas[1], 2001)
    labi = v[np.asarray(funkcija(v)) <= q_min + pielaide]
    return float(labi.min()), float(labi.max())
