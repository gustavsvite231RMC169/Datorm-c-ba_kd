"""Interaktīvs ekonomiskās braukšanas simulators (Pygame).

Tu vadi auto: ar bultiņām maini ātrumu un redzi, cik degvielas un naudas
patērē. Patēriņš nāk no modeļa, kas pielāgots mūsu mērījumiem.

Vadība:
  ↑ / ↓   ātrums +5 / −5 km/h          SPACE  pauze
  R       sākt no jauna                 S      saglabāt ekrānuzņēmumu
  ESC     iziet

Laiks simulācijā iet 60 reizes ātrāk: 1 sekunde ekrānā = 1 minūte braucienā.

Palaišana no repozitorija saknes:
  python -m src.simulators
  python -m src.simulators --ekranuznemums   # bez loga, tikai saglabā attēlu ziņojumam
"""
from __future__ import annotations
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from src import dati, modelis
from src.stils import GRAFIKU_MAPE, KRASAS

V_MIN, V_MAX, V_SOLIS = 30, 130, 5
# Mūsu BMW E46 foto (fons izgriezts, numurzīme aizmiglota). Ja faila nav, auto zīmē ar taisnstūriem.
AUTO_ATTELS = Path(__file__).resolve().parent.parent / "assets" / "bmw_e46.png"
ATLAUTAIS = 90          # km/h ārpus apdzīvotām vietām Latvijā
LAIKA_PALIELINAJUMS = 60


@dataclass
class Brauciens:
    """Brauciena stāvoklis. Tīra loģika bez Pygame, tāpēc to var pārbaudīt ar testiem."""
    paterins_fn: object          # Q(v), l/100 km
    cena_eur_l: float
    atrums_kmh: float = 50.0
    attalums_km: float = 0.0
    degviela_l: float = 0.0
    laiks_h: float = 0.0

    def mainit_atrumu(self, delta):
        self.atrums_kmh = float(np.clip(self.atrums_kmh + delta, V_MIN, V_MAX))

    def paterins(self):
        """Pašreizējais patēriņš, l/100 km."""
        return float(self.paterins_fn(self.atrums_kmh))

    def paterins_stunda(self):
        """Pašreizējais patēriņš, l/h = Q · v / 100."""
        return self.paterins() * self.atrums_kmh / 100

    def solis(self, dt_h):
        """Pabīda simulāciju uz priekšu par dt_h stundām."""
        ds = self.atrums_kmh * dt_h
        self.attalums_km += ds
        self.degviela_l += self.paterins() * ds / 100
        self.laiks_h += dt_h

    @property
    def izmaksas_eur(self):
        return self.degviela_l * self.cena_eur_l

    @property
    def videjais_paterins(self):
        return 100 * self.degviela_l / self.attalums_km if self.attalums_km > 0 else 0.0


def _krasa(hex_krasa):
    hex_krasa = hex_krasa.lstrip("#")
    return tuple(int(hex_krasa[i:i + 2], 16) for i in (0, 2, 4))


def izveidot_braucienu():
    """Pielāgo modeli mērījumiem un izveido braucienu."""
    p = dati.nolasit_auto_parametrus()
    apk = dati.apkopot_pa_atrumiem(dati.nolasit_merijumus())
    popt, _ = modelis.pielagot(apk["atrums_kmh"], apk["paterins_l100km"], apk["nenoteiktiba"])
    fn = lambda v: modelis.empiriskais_modelis(v, *popt)
    return Brauciens(fn, p["degvielas_cena"]), fn


def main(tikai_attels=False):
    import os
    if tikai_attels:
        os.environ["SDL_VIDEODRIVER"] = "dummy"   # bez loga, lai var palaist arī serverī
    import pygame

    brauciens, fn = izveidot_braucienu()
    v_opt, q_min = modelis.optimalais_atrums(fn)
    diap = modelis.praktiskais_diapazons(fn, 0.1)

    pygame.init()
    W, H = 960, 540
    ekrans = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Ekonomiskās braukšanas simulators: BMW E46 320i")
    fonts = pygame.font.SysFont("dejavusans,arial", 20)
    liels = pygame.font.SysFont("dejavusans,arial", 34, bold=True)
    pulkstenis = pygame.time.Clock()
    auto_bilde = None
    if AUTO_ATTELS.exists():
        auto_bilde = pygame.image.load(str(AUTO_ATTELS)).convert_alpha()
        platums = 210
        auto_bilde = pygame.transform.smoothscale(
            auto_bilde, (platums, round(auto_bilde.get_height() * platums / auto_bilde.get_width())))

    FONS, TEKSTS = (245, 244, 240), (40, 40, 40)
    CELS, LINIJA = (70, 74, 80), (235, 235, 235)
    AUTO, DATI, MODELIS = _krasa(KRASAS["modelis"]), _krasa(KRASAS["merijumi"]), _krasa(KRASAS["papildu1"])
    BRIDINAJUMS = (180, 40, 40)

    # Q(v) grafika laukums
    gx, gy, gw, gh = 520, 215, 400, 255
    v_ass = np.linspace(V_MIN, V_MAX, 200)
    q_ass = fn(v_ass)
    q_lo, q_hi = float(q_ass.min()) - 0.3, float(q_ass.max()) + 0.3

    def uz_ekranu(v, q):
        x = gx + (v - V_MIN) / (V_MAX - V_MIN) * gw
        y = gy + gh - (q - q_lo) / (q_hi - q_lo) * gh
        return int(x), int(y)

    nobide = 0.0
    pauze = False
    kadri = 0
    darbojas = True
    while darbojas:
        dt_s = pulkstenis.tick(60) / 1000
        for notikums in pygame.event.get():
            if notikums.type == pygame.QUIT:
                darbojas = False
            elif notikums.type == pygame.KEYDOWN:
                if notikums.key == pygame.K_ESCAPE:
                    darbojas = False
                elif notikums.key == pygame.K_UP:
                    brauciens.mainit_atrumu(+V_SOLIS)
                elif notikums.key == pygame.K_DOWN:
                    brauciens.mainit_atrumu(-V_SOLIS)
                elif notikums.key == pygame.K_SPACE:
                    pauze = not pauze
                elif notikums.key == pygame.K_r:
                    brauciens, _ = izveidot_braucienu()
                elif notikums.key == pygame.K_s:
                    GRAFIKU_MAPE.mkdir(parents=True, exist_ok=True)
                    pygame.image.save(ekrans, str(GRAFIKU_MAPE / "simulators.png"))

        if tikai_attels:              # ekrānuzņēmumam: pusstunda pie 80 km/h
            brauciens.atrums_kmh = 80
            dt_s = 1 / 60 * 30
        if not pauze:
            brauciens.solis(dt_s * LAIKA_PALIELINAJUMS / 3600)
            nobide = (nobide + brauciens.atrums_kmh * dt_s * 3) % 80

        # --- zīmēšana ---
        ekrans.fill(FONS)
        # ceļš ar kustīgām līnijām un auto
        pygame.draw.rect(ekrans, CELS, (0, 70, W, 110))
        for x in range(-80, W + 80, 80):
            pygame.draw.rect(ekrans, LINIJA, (int(x - nobide), 122, 40, 6))
        if auto_bilde is not None:
            # riteņi uz ceļa joslas apakšdaļas, auto centrs x = 250 kā iepriekš
            ekrans.blit(auto_bilde, auto_bilde.get_rect(midbottom=(250, 172)))
        else:
            pygame.draw.rect(ekrans, AUTO, (180, 95, 140, 42), border_radius=10)
            pygame.draw.rect(ekrans, AUTO, (215, 78, 75, 25), border_radius=8)
            for rx in (210, 290):
                pygame.draw.circle(ekrans, (30, 30, 30), (rx, 140), 14)

        # rādītāji
        v = brauciens.atrums_kmh
        ekrans.blit(liels.render(f"{v:.0f} km/h", True, BRIDINAJUMS if v > ATLAUTAIS else TEKSTS), (30, 205))
        rindas = [
            f"Patēriņš tagad: {brauciens.paterins():.2f} l/100 km  ({brauciens.paterins_stunda():.2f} l/h)",
            f"Nobraukts: {brauciens.attalums_km:.1f} km   Laiks: {brauciens.laiks_h * 60:.0f} min",
            f"Degviela: {brauciens.degviela_l:.2f} l   Izmaksas: {brauciens.izmaksas_eur:.2f} EUR",
            f"Vidējais patēriņš: {brauciens.videjais_paterins:.2f} l/100 km",
            f"Ekonomiskākais: {v_opt:.0f} km/h ({q_min:.2f} l/100 km)",
        ]
        for i, r in enumerate(rindas):
            ekrans.blit(fonts.render(r, True, TEKSTS), (30, 260 + 32 * i))
        if v > ATLAUTAIS:
            ekrans.blit(fonts.render("Virs 90 km/h: ārpus apdzīvotām vietām nav atļauts", True, BRIDINAJUMS), (30, 430))
        ekrans.blit(fonts.render("↑/↓ ātrums   SPACE pauze   R no jauna   S attēls   ESC iziet", True, (110, 110, 110)),
                    (30, 512))

        # Q(v) grafiks
        x0, _ = uz_ekranu(diap[0], q_lo)
        x1, _ = uz_ekranu(diap[1], q_lo)
        pygame.draw.rect(ekrans, (225, 228, 230), (x0, gy, x1 - x0, gh))
        pygame.draw.rect(ekrans, (150, 150, 150), (gx, gy, gw, gh), 1)
        xa, _ = uz_ekranu(ATLAUTAIS, q_lo)
        pygame.draw.line(ekrans, BRIDINAJUMS, (xa, gy), (xa, gy + gh), 1)
        ekrans.blit(fonts.render("robeža 90", True, BRIDINAJUMS), (xa + 4, gy + 4))
        pygame.draw.lines(ekrans, MODELIS, False, [uz_ekranu(a, b) for a, b in zip(v_ass, q_ass)], 3)
        pygame.draw.circle(ekrans, DATI, uz_ekranu(v, brauciens.paterins()), 8)
        ekrans.blit(fonts.render("Patēriņš Q(v), l/100 km", True, TEKSTS), (gx, gy - 28))
        for vv in (30, 60, 90, 120):
            x, _ = uz_ekranu(vv, q_lo)
            ekrans.blit(fonts.render(str(vv), True, (110, 110, 110)), (x - 12, gy + gh + 4))

        pygame.display.flip()
        kadri += 1
        if tikai_attels and kadri >= 60:
            GRAFIKU_MAPE.mkdir(parents=True, exist_ok=True)
            cels = GRAFIKU_MAPE / "simulators.png"
            pygame.image.save(ekrans, str(cels))
            print("Saglabāts:", cels)
            darbojas = False

    pygame.quit()


if __name__ == "__main__":
    main(tikai_attels="--ekranuznemums" in sys.argv)
