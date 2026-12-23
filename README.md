# sensor-calibration-fit

Small, dependency-free tool to calibrate thin-film / FSR pressure sensors from
bench measurements, and to convert raw ADC readings back to force.

Film pressure sensors do not respond linearly to load. Their resistance falls
roughly as a power of the applied force, so the ADC counts an MCU sees usually
follow

    S = a * F^b        S = raw counts, F = force in grams

Fitting that curve on a handful of known loads is enough to get a usable
force readout in the field, and it is the first thing to check when a film
sensor "feels" wrong at the low end or saturates early.

## What it does

1. Reads `load_g,raw_counts` samples from a CSV.
2. Fits `a` and `b` with a least-squares line in log-log space.
3. Prints the fit, R², and the per-sample error.
4. Optionally writes the per-sample inverted force back out for inspection.

## Usage

```bash
python3 calib_fit.py samples.csv
python3 calib_fit.py samples.csv --out calibrated.csv
```

`samples.csv`:

```csv
load_g,raw_counts
100,220
250,430
500,760
1000,1330
2000,2350
3000,3300
```

Output:

```
samples      : 6
model        : S = a * F^b   (F in grams, S in ADC counts)
a            : 5.33833
b            : 0.8003
R^2 (log-log): 0.99949
```

## Notes from the bench

- Sample at least 5 loads, and include one point near the low end of the range
  you care about: that is where the fit error is largest.
- Keep the contact area constant between samples, otherwise the "force" axis is
  really a pressure axis and the fit will not transfer to the real application.
- Creep and hysteresis of film sensors show up as scatter at each load; take a
  short settling time before recording, and note the dwell time in your data.
- Zero-load counts drift with temperature. Re-zero before each session.

## Requirements

Python 3.8+, standard library only.

## Context

Written while doing sourcing and application engineering for thin-film pressure
sensors (CNSCAN / robust-case). Related work: <https://robust-case.com>

## License

MIT
