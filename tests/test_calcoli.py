import math
import unittest

from calcolatore_impianti import (caduta_tensione, corrente_impiego, dimensiona_cavo,
                                  dimensiona_fotovoltaico, verifica_stringa)


class TestCavi(unittest.TestCase):
    def test_corrente_monofase(self):
        self.assertAlmostEqual(corrente_impiego(2300, 230, 1.0), 10.0)

    def test_corrente_trifase(self):
        self.assertAlmostEqual(corrente_impiego(400 * math.sqrt(3) * 10, 400, 1.0, trifase=True), 10.0)

    def test_caduta_resistiva(self):
        # cos(phi) = 1: resta solo la parte resistiva, 2 * 10 m * 10 A * rho / 2,5
        dv, _ = caduta_tensione(10, 10, 2.5, 230, cos_phi=1.0)
        self.assertAlmostEqual(dv, 2 * 10 * 10 * (0.017241 * 1.1965) / 2.5, places=6)

    def test_linea_corta(self):
        r = dimensiona_cavo(3000, 10)
        self.assertEqual(r.sezione_mm2, 1.5)  # Ib 14,5 A -> In 16 A <= Iz 19,5 A
        self.assertEqual(r.interruttore_a, 16)
        self.assertLessEqual(r.caduta_percento, 4)

    def test_linea_lunga_aumenta_sezione(self):
        corta = dimensiona_cavo(3000, 10)
        lunga = dimensiona_cavo(3000, 80)
        self.assertGreater(lunga.sezione_mm2, corta.sezione_mm2)
        self.assertLessEqual(lunga.caduta_percento, 4)

    def test_coordinamento_protezione(self):
        r = dimensiona_cavo(7000, 20, k=0.8)
        self.assertLessEqual(r.corrente_impiego, r.interruttore_a)
        self.assertLessEqual(r.interruttore_a, r.portata_a)

    def test_carico_impossibile(self):
        with self.assertRaises(ValueError):
            dimensiona_cavo(500_000, 500)


class TestFotovoltaico(unittest.TestCase):
    def test_dimensionamento(self):
        r = dimensiona_fotovoltaico(4000, potenza_modulo_wp=430, resa_kwh_kwp=1350)
        self.assertEqual(r.numero_moduli, 7)  # 4000/1350 = 2,96 kWp -> 6,9 moduli
        self.assertAlmostEqual(r.potenza_kwp, 3.01)
        self.assertGreaterEqual(r.copertura_percento, 100)

    def test_stringa(self):
        # Modulo tipo: Voc 38,9 V, Vmp 32,6 V; inverter 600 V, MPPT 90-560 V
        r = verifica_stringa(38.9, 32.6, -0.26, -0.34, 600, 90, 560)
        self.assertEqual(r.moduli_max, 14)
        self.assertEqual(r.moduli_min, 4)

    def test_stringa_incompatibile(self):
        with self.assertRaises(ValueError):
            verifica_stringa(38.9, 32.6, -0.26, -0.34, 60, 90, 560)


if __name__ == "__main__":
    unittest.main()
