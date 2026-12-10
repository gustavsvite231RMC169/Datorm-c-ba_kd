"""Fizikālais degvielas patēriņa modelis, tā pielāgošana un izmaksu kalkulators.

Patēriņš uz attālumu:
    Q(v) = (F_a + F_r) / (eta * E) + P0 / (v * E)
    F_a = 1/2 * rho * Cd * A * v^2      (gaisa pretestība)
    F_r = Crr * m * g                    (rites pretestība)
    P0 = tukšgaitas patēriņa (degvielas) jauda, W
    E  = degvielas enerģijas blīvums, J/l
Tas ir formā Q(v) = a/v + b + c*v^2.
"""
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
# Paplašinājumi (B loma): vējš, modeļa novērtējums, apgriezienu modelis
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


def degvielas_jauda(v_kmh, q_l100km, p: dict):
    """Pārrēķina patēriņu uz attālumu degvielas ķīmiskajā jaudā P_d = Q·v·E, W."""
    E = ENERGIJAS_BLIVUMS.get(p.get("degvielas_veids", "benzins"), 32e6)
    return np.asarray(q_l100km, dtype=float) / M_UZ_100KM * kmh_uz_ms(v_kmh) * E


def pretestibas_jauda(v_kmh, p: dict):
    """Jauda, kas vajadzīga gaisa un rites pretestības pārvarēšanai, W."""
    f_gaisa, f_rites = pretestibas_speki(v_kmh, p)
    return (f_gaisa + f_rites) * kmh_uz_ms(v_kmh)


def pielagot_apgriezienu_modeli(v_kmh, n_apgr, q_l100km, p: dict) -> dict:
    """Pielāgo modeli, kurā iekšējo zudumu jauda pieaug ar dzinēja apgriezieniem.

    Klasiskais modelis pieņem konstantu P0. Patiesībā berzes un sūknēšanas zudumi
    aug ar apgriezieniem, tāpēc tajā pašā ātrumā zemākā pārnesumā patēriņš ir lielāks.
    Modelis (Vilansa taisne, papildināta ar apgriezieniem):

        P_d = P0 + k_n·n + P_pret / η

    Tas ir lineārs attiecībā pret (P0, k_n, 1/η), tāpēc to atrisina ar mazāko
    kvadrātu metodi (np.linalg.lstsq) uz atsevišķiem mērījumiem.

    Atgriež vārdnīcu ar P0 [W], k_n [W/(apgr./min)], eta un to standartnovirzēm.
    """
    v_kmh = np.asarray(v_kmh, dtype=float)
    n_apgr = np.asarray(n_apgr, dtype=float)
    y = degvielas_jauda(v_kmh, q_l100km, p)
    X = np.column_stack([np.ones_like(v_kmh), n_apgr, pretestibas_jauda(v_kmh, p)])
    koef, *_ = np.linalg.lstsq(X, y, rcond=None)
    brivibas_pakapes = max(len(y) - X.shape[1], 1)
    s2 = np.sum((y - X @ koef) ** 2) / brivibas_pakapes
    std = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    P0, k_n, inv_eta = koef
    return {
        "P0": P0, "P0_std": std[0],
        "k_n": k_n, "k_n_std": std[1],
        "eta": 1 / inv_eta, "eta_std": std[2] / inv_eta**2,  # kļūdas pārnese: d(1/x) = dx/x²
    }


def paterins_apgriezienu_modelis(v_kmh, n_apgr, koef: dict, p: dict):
    """Patēriņš l/100 km pēc apgriezienu modeļa dotajam ātrumam un apgriezieniem."""
    E = ENERGIJAS_BLIVUMS.get(p.get("degvielas_veids", "benzins"), 32e6)
    p_d = koef["P0"] + koef["k_n"] * np.asarray(n_apgr, dtype=float) + pretestibas_jauda(v_kmh, p) / koef["eta"]
    return p_d / (kmh_uz_ms(v_kmh) * E) * M_UZ_100KM
