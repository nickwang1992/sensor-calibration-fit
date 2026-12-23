#!/usr/bin/env python3
"""Calibrate a thin-film / FSR pressure sensor from raw ADC counts.

Typical workflow
----------------
1. Load the sensor with a set of known weights (e.g. 50 g .. 5 kg) on a fixed
   contact area, and record the raw ADC counts the sensor produces at each load.
2. Run this script to fit the sensor's response curve S = a * F^b
   (F = applied force in grams, S = raw counts).
3. Feed ADC readings from production later and convert them back to force
   with the fitted coefficients.

Usage
-----
    python3 calib_fit.py samples.csv --out calibrated.csv

`samples.csv` must contain two columns: `load_g,raw_counts` (a header row is
expected; lines starting with '#' and blank lines are ignored).

The script uses only the standard library so it can run on a bench PC without
numpy. For a least-squares fit in log-log space we minimise the squared error
of ln(S) - (ln a + b * ln F), which is the standard approach for FSR-type
sensors whose response is close to a power law.
"""

import argparse
import csv
import math
import sys


def read_samples(path):
    samples = []
    with open(path, newline="", encoding="utf-8") as fh:
        rows = [ln for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]
    reader = csv.DictReader(rows)
    if not reader.fieldnames or "load_g" not in reader.fieldnames \
            or "raw_counts" not in reader.fieldnames:
        sys.exit("CSV must have columns: load_g,raw_counts")
    for i, row in enumerate(reader, start=2):
        try:
            load = float(row["load_g"])
            counts = float(row["raw_counts"])
        except (TypeError, ValueError):
            sys.exit("bad number on line %d: %r" % (i, row))
        if load <= 0 or counts <= 0:
            # zero load / zero counts cannot enter a log-log fit
            continue
        samples.append((load, counts))
    if len(samples) < 3:
        sys.exit("need at least 3 positive (load, counts) samples")
    return samples


def fit_power_law(samples):
    xs = [math.log(f) for f, _ in samples]
    ys = [math.log(s) for _, s in samples]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    ln_a = my - b * mx
    a = math.exp(ln_a)

    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (ln_a + b * x)) ** 2 for x, y in zip(xs, ys))
    r2 = 1 - ss_res / ss_tot if ss_tot else float("nan")
    return a, b, r2


def main():
    ap = argparse.ArgumentParser(description="Fit S = a * F^b for a film pressure sensor")
    ap.add_argument("csv", help="input samples: load_g,raw_counts")
    ap.add_argument("--out", help="write per-sample calibrated force to this CSV")
    args = ap.parse_args()

    samples = read_samples(args.csv)
    a, b, r2 = fit_power_law(samples)

    print("samples      : %d" % len(samples))
    print("model        : S = a * F^b   (F in grams, S in ADC counts)")
    print("a            : %.6g" % a)
    print("b            : %.4f" % b)
    print("R^2 (log-log): %.5f" % r2)
    print()
    print("%10s %12s %12s %10s" % ("load(g)", "counts", "fit", "err%"))
    for load, counts in samples:
        predicted = a * load ** b
        err = (predicted - counts) / counts * 100
        print("%10.1f %12.1f %12.1f %9.1f%%" % (load, counts, predicted, err))

    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["load_g", "raw_counts", "fitted_force_g", "err_pct"])
            for load, counts in samples:
                force = (counts / a) ** (1 / b)
                w.writerow([load, counts, round(force, 2), round((force - load) / load * 100, 2)])
        print("\nwrote %s" % args.out)


if __name__ == "__main__":
    main()
