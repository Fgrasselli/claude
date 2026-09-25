"""Interfaccia a riga di comando: python -m calcolatore_impianti <comando> ..."""

import argparse

from .calcoli import dimensiona_cavo, dimensiona_fotovoltaico, verifica_stringa


def _num(valore: float, decimali: int = 2) -> str:
    """Formatta un numero all'italiana (virgola decimale, punto per le migliaia)."""
    testo = f"{valore:,.{decimali}f}"
    return testo.replace(",", "X").replace(".", ",").replace("X", ".")


def cmd_cavo(a):
    r = dimensiona_cavo(a.potenza, a.lunghezza, a.tensione, a.cosphi, a.trifase, a.caduta_max, a.k)
    print(f"Corrente di impiego Ib : {_num(r.corrente_impiego)} A")
    print(f"Sezione consigliata    : {_num(r.sezione_mm2, 1)} mm²")
    print(f"Portata Iz             : {_num(r.portata_a, 1)} A")
    print(f"Interruttore In        : {r.interruttore_a} A")
    print(f"Caduta di tensione     : {_num(r.caduta_v)} V ({_num(r.caduta_percento)} %)")


def cmd_fv(a):
    r = dimensiona_fotovoltaico(a.consumo, a.modulo, a.resa, a.superficie_modulo, a.copertura / 100)
    print(f"Potenza impianto       : {_num(r.potenza_kwp)} kWp")
    print(f"Numero moduli          : {r.numero_moduli}")
    print(f"Superficie occupata    : {_num(r.superficie_m2, 1)} m²")
    print(f"Produzione stimata     : {_num(r.produzione_annua_kwh, 0)} kWh/anno")
    print(f"Copertura dei consumi  : {_num(r.copertura_percento, 0)} %")


def cmd_stringa(a):
    r = verifica_stringa(a.voc, a.vmp, a.beta_voc, a.beta_vmp, a.vmax_inverter,
                         a.mppt_min, a.mppt_max, a.tmin, a.tmax)
    print(f"Voc modulo a {a.tmin:g} °C   : {_num(r.voc_max_modulo)} V")
    print(f"Vmp modulo a {a.tmax:g} °C    : {_num(r.vmp_min_modulo)} V")
    print(f"Moduli in serie       : da {r.moduli_min} a {r.moduli_max}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="calcolatore_impianti", description=__doc__)
    sub = p.add_subparsers(dest="comando", required=True)

    c = sub.add_parser("cavo", help="sezione del cavo, protezione e caduta di tensione")
    c.add_argument("--potenza", type=float, required=True, help="potenza del carico [W]")
    c.add_argument("--lunghezza", type=float, required=True, help="lunghezza della linea [m]")
    c.add_argument("--tensione", type=float, default=230, help="tensione [V] (default 230)")
    c.add_argument("--cosphi", type=float, default=0.9, help="fattore di potenza (default 0,9)")
    c.add_argument("--trifase", action="store_true", help="linea trifase (usare --tensione 400)")
    c.add_argument("--caduta-max", type=float, default=4.0, help="caduta massima [%%] (default 4)")
    c.add_argument("--k", type=float, default=1.0, help="fattore di correzione della portata")
    c.set_defaults(func=cmd_cavo)

    f = sub.add_parser("fv", help="dimensionamento impianto fotovoltaico")
    f.add_argument("--consumo", type=float, required=True, help="consumo annuo [kWh]")
    f.add_argument("--modulo", type=float, default=430, help="potenza del modulo [Wp]")
    f.add_argument("--resa", type=float, default=1350, help="resa del sito [kWh/kWp anno]")
    f.add_argument("--superficie-modulo", type=float, default=1.95, help="superficie modulo [m²]")
    f.add_argument("--copertura", type=float, default=100, help="copertura obiettivo [%%]")
    f.set_defaults(func=cmd_fv)

    s = sub.add_parser("stringa", help="moduli in serie compatibili con l'inverter")
    s.add_argument("--voc", type=float, required=True, help="Voc del modulo a STC [V]")
    s.add_argument("--vmp", type=float, required=True, help="Vmp del modulo a STC [V]")
    s.add_argument("--beta-voc", type=float, required=True, help="coefficiente Voc [%%/°C]")
    s.add_argument("--beta-vmp", type=float, required=True, help="coefficiente Pmax/Vmp [%%/°C]")
    s.add_argument("--vmax-inverter", type=float, required=True, help="tensione DC max inverter [V]")
    s.add_argument("--mppt-min", type=float, required=True, help="tensione MPPT minima [V]")
    s.add_argument("--mppt-max", type=float, required=True, help="tensione MPPT massima [V]")
    s.add_argument("--tmin", type=float, default=-10, help="temperatura minima [°C]")
    s.add_argument("--tmax", type=float, default=70, help="temperatura massima cella [°C]")
    s.set_defaults(func=cmd_stringa)

    args = p.parse_args(argv)
    try:
        args.func(args)
    except ValueError as e:
        p.exit(1, f"Errore: {e}\n")


if __name__ == "__main__":
    main()
