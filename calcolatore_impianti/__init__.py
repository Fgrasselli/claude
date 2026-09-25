"""Calcolatore per impianti elettrici e fotovoltaici."""

from .calcoli import (caduta_tensione, corrente_impiego, dimensiona_cavo,
                      dimensiona_fotovoltaico, verifica_stringa)

__all__ = ["caduta_tensione", "corrente_impiego", "dimensiona_cavo",
           "dimensiona_fotovoltaico", "verifica_stringa"]
