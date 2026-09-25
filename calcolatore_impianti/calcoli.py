"""Calcoli tecnici per impianti elettrici e fotovoltaici.

Formule usate:
- Caduta di tensione (CEI 64-8, art. 525):
    monofase:  dV = 2 * L * Ib * (r*cos(phi) + x*sin(phi))
    trifase:   dV = sqrt(3) * L * Ib * (r*cos(phi) + x*sin(phi))
  con r = rho / S [ohm/m] e x = reattanza di linea [ohm/m].
- Coordinamento cavo/protezione (CEI 64-8, art. 433): Ib <= In <= Iz.
- Tensione delle stringhe FV con i coefficienti di temperatura del modulo:
    V(T) = V_stc * (1 + beta/100 * (T - 25)).

Le portate sono quelle della IEC 60364-5-52, Tab. B.52.4 (metodo di posa C,
cavo in rame isolato in PVC, 70 °C, temperatura ambiente 30 °C). Per altre
condizioni di posa va passato il fattore di correzione complessivo `k`
(temperatura, raggruppamento) ricavato dalle tabelle CEI-UNEL 35024/1.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# Resistività del rame a 70 °C (temperatura di esercizio del PVC) [ohm*mm²/m]:
# 0,017241 * (1 + 0,00393 * (70 - 20)) ≈ 0,0206
RHO_RAME_70 = 0.017241 * (1 + 0.00393 * 50)

# Reattanza tipica di un cavo multipolare in bassa tensione [ohm/m] (0,08 ohm/km).
REATTANZA_TIPICA = 0.08e-3

SEZIONI_MM2 = (1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120)

# IEC 60364-5-52 Tab. B.52.4, metodo C, rame/PVC [A]
PORTATE_METODO_C = {
    2: (19.5, 27, 36, 46, 63, 85, 112, 138, 168, 213, 258, 299),
    3: (17.5, 24, 32, 41, 57, 76, 96, 119, 144, 184, 223, 259),
}

# Taglie normalizzate degli interruttori magnetotermici [A]
TAGLIE_INTERRUTTORI = (6, 10, 13, 16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 250)


# --------------------------------------------------------------------------- #
# Cavi
# --------------------------------------------------------------------------- #

def corrente_impiego(potenza_w: float, tensione_v: float, cos_phi: float = 0.9,
                     trifase: bool = False) -> float:
    """Corrente di impiego Ib [A] di un carico."""
    if potenza_w <= 0 or tensione_v <= 0 or not 0 < cos_phi <= 1:
        raise ValueError("potenza, tensione e cos(phi) devono essere positivi (cos(phi) <= 1)")
    fattore = math.sqrt(3) if trifase else 1.0
    return potenza_w / (fattore * tensione_v * cos_phi)


def caduta_tensione(corrente_a: float, lunghezza_m: float, sezione_mm2: float,
                    tensione_v: float, cos_phi: float = 0.9, trifase: bool = False,
                    rho: float = RHO_RAME_70, x_ohm_m: float = REATTANZA_TIPICA) -> tuple[float, float]:
    """Restituisce la caduta di tensione come (volt, percentuale)."""
    r = rho / sezione_mm2
    sin_phi = math.sqrt(1 - cos_phi ** 2)
    fattore = math.sqrt(3) if trifase else 2.0
    dv = fattore * lunghezza_m * corrente_a * (r * cos_phi + x_ohm_m * sin_phi)
    return dv, dv / tensione_v * 100


@dataclass
class RisultatoCavo:
    corrente_impiego: float
    sezione_mm2: float
    portata_a: float
    interruttore_a: int
    caduta_v: float
    caduta_percento: float


def dimensiona_cavo(potenza_w: float, lunghezza_m: float, tensione_v: float = 230,
                    cos_phi: float = 0.9, trifase: bool = False,
                    caduta_max_percento: float = 4.0, k: float = 1.0) -> RisultatoCavo:
    """Sceglie la sezione minima che rispetta portata, protezione e caduta di tensione.

    `k` è il fattore di correzione complessivo della portata (1 = condizioni di tabella).
    """
    ib = corrente_impiego(potenza_w, tensione_v, cos_phi, trifase)
    portate = PORTATE_METODO_C[3 if trifase else 2]
    for sezione, portata in zip(SEZIONI_MM2, portate):
        iz = portata * k
        interruttore = next((t for t in TAGLIE_INTERRUTTORI if t >= ib), None)
        if interruttore is None or interruttore > iz:
            continue
        dv, dv_pct = caduta_tensione(ib, lunghezza_m, sezione, tensione_v, cos_phi, trifase)
        if dv_pct <= caduta_max_percento:
            return RisultatoCavo(ib, sezione, iz, interruttore, dv, dv_pct)
    raise ValueError("Nessuna sezione fino a 120 mm² soddisfa i requisiti: rivedere linea o carico")


# --------------------------------------------------------------------------- #
# Fotovoltaico
# --------------------------------------------------------------------------- #

@dataclass
class RisultatoFV:
    potenza_kwp: float
    numero_moduli: int
    superficie_m2: float
    produzione_annua_kwh: float
    copertura_percento: float


def dimensiona_fotovoltaico(consumo_annuo_kwh: float, potenza_modulo_wp: float = 430,
                            resa_kwh_kwp: float = 1350, superficie_modulo_m2: float = 1.95,
                            copertura_obiettivo: float = 1.0) -> RisultatoFV:
    """Dimensiona un impianto FV sul consumo annuo.

    `resa_kwh_kwp` è la produzione specifica annua del sito: il valore di default
    (1350 kWh/kWp) è indicativo per il Centro Italia; per un progetto usare il
    dato PVGIS del sito reale (orientamento, inclinazione, ombre).
    """
    if consumo_annuo_kwh <= 0 or potenza_modulo_wp <= 0 or resa_kwh_kwp <= 0:
        raise ValueError("consumo, potenza del modulo e resa devono essere positivi")
    kwp_necessari = consumo_annuo_kwh * copertura_obiettivo / resa_kwh_kwp
    moduli = math.ceil(kwp_necessari * 1000 / potenza_modulo_wp)
    kwp = moduli * potenza_modulo_wp / 1000
    produzione = kwp * resa_kwh_kwp
    return RisultatoFV(kwp, moduli, moduli * superficie_modulo_m2, produzione,
                       produzione / consumo_annuo_kwh * 100)


@dataclass
class RisultatoStringa:
    moduli_min: int
    moduli_max: int
    voc_max_modulo: float
    vmp_min_modulo: float


def verifica_stringa(voc_v: float, vmp_v: float, beta_voc_pct: float, beta_vmp_pct: float,
                     v_max_inverter: float, v_mppt_min: float, v_mppt_max: float,
                     t_min_c: float = -10, t_max_cella_c: float = 70) -> RisultatoStringa:
    """Numero minimo e massimo di moduli in serie compatibili con l'inverter.

    I coefficienti `beta` sono in %/°C e negativi (es. -0,26 per Voc), come da
    scheda tecnica del modulo.
    """
    voc_freddo = voc_v * (1 + beta_voc_pct / 100 * (t_min_c - 25))
    vmp_freddo = vmp_v * (1 + beta_vmp_pct / 100 * (t_min_c - 25))
    vmp_caldo = vmp_v * (1 + beta_vmp_pct / 100 * (t_max_cella_c - 25))
    n_max = min(math.floor(v_max_inverter / voc_freddo), math.floor(v_mppt_max / vmp_freddo))
    n_min = math.ceil(v_mppt_min / vmp_caldo)
    if n_min > n_max:
        raise ValueError("Modulo e inverter non compatibili: nessuna lunghezza di stringa valida")
    return RisultatoStringa(n_min, n_max, voc_freddo, vmp_caldo)
