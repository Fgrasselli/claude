# Calcolatore impianti

Calcoli tecnici rapidi per impianti elettrici e fotovoltaici, in Python (solo libreria standard, Python 3.9+).

## Comandi

```bash
# Sezione del cavo, interruttore e caduta di tensione (linea monofase 230 V)
python3 -m calcolatore_impianti cavo --potenza 3000 --lunghezza 40

# Linea trifase 400 V, fattore di correzione della portata 0,8
python3 -m calcolatore_impianti cavo --potenza 15000 --lunghezza 60 --tensione 400 --trifase --k 0.8

# Dimensionamento fotovoltaico sul consumo annuo
python3 -m calcolatore_impianti fv --consumo 4500 --modulo 430 --resa 1350

# Moduli in serie compatibili con l'inverter (dati dalle schede tecniche)
python3 -m calcolatore_impianti stringa --voc 38.9 --vmp 32.6 --beta-voc -0.26 --beta-vmp -0.34 \
    --vmax-inverter 600 --mppt-min 90 --mppt-max 560
```

## Criteri di calcolo

- **Cavi**: verifica Ib ≤ In ≤ Iz (CEI 64-8, art. 433) e caduta di tensione entro il 4% (CEI 64-8, art. 525),
  con resistività del rame a 70 °C e reattanza di 0,08 Ω/km.
  Portate da IEC 60364-5-52 Tab. B.52.4 (metodo di posa C, rame/PVC, 30 °C). Per altre pose passare `--k`
  ricavato dalle tabelle CEI-UNEL 35024/1.
- **Fotovoltaico**: la resa di default (1350 kWh/kWp) è indicativa per il Centro Italia; per il progetto
  usare il valore PVGIS del sito.
- **Stringhe**: Voc alla temperatura minima entro la tensione massima dell'inverter e Vmp tra i limiti MPPT
  alle temperature estreme.

Il risultato è un pre-dimensionamento: la verifica finale resta a cura del progettista.

## Test

```bash
python3 -m unittest -v
```
