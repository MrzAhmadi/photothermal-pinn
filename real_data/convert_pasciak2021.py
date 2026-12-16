"""Converts the four cuvette curves of Figure 2A in the Paściak et al. 2021 data file (Zenodo 10.5281/zenodo.6334826)
into CSV files in the format of real_data/. Raw samples are kept: no interpolation, no smoothing, no fit.
Usage: python -I convert_pasciak.py <data.xlsx> <output dir>"""
import csv
import hashlib
import sys

import numpy as np
import openpyxl

src, out = sys.argv[1], sys.argv[2]
print("md5", hashlib.md5(open(src, "rb").read()).hexdigest())

T_ON, HEAT = 70.0, 45 * 60.0          # paper: shutter opened 70 s after the recording started; laser off after 45 min
T_ROOM = 23.0                         # paper: air-conditioned room at 23 °C (nominal offset; the file holds the temperature increase)
FILES = {"Top": "pasciak2021_au_sio2_532nm_top.csv", "Top Stirring": "pasciak2021_au_sio2_532nm_top_stirring.csv",
         "Front Stirring": "pasciak2021_au_sio2_532nm_front_stirring.csv", "Front": "pasciak2021_au_sio2_532nm_front.csv"}

num = lambda v: isinstance(v, (int, float))
rows = list(openpyxl.load_workbook(src, data_only=True, read_only=True)["Figure2a"].iter_rows(values_only=True))
assert rows[0][:3] == ("Time", "Temperature increase", "std") and rows[1][:2] == ("s", "°C"), rows[:2]
for j, name in enumerate(rows[2][1::3][:4]):
    c = 3 * j
    data = [(r[c], r[c + 1], r[c + 2] if num(r[c + 2]) else float("nan")) for r in rows[3:] if num(r[c]) and num(r[c + 1])]
    t, y, s = (np.array(v, dtype=float) for v in zip(*data))
    assert np.all(np.diff(t) > 0), name
    keep = t >= T_ON
    t, y, s = t[keep] - T_ON, y[keep], s[keep]
    path = f"{out}/{FILES[name]}"
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["time_s", "delta_T_C", "T_C", "laser_on", "std_C"])
        for ti, yi, si in zip(t, y, s):
            w.writerow([f"{ti:.3f}".rstrip("0").rstrip("."), repr(float(yi)), f"{T_ROOM + yi:.5f}", int(ti < HEAT), "" if np.isnan(si) else repr(float(si))])
    on, off = y[t < HEAT], y[t >= HEAT]
    print(f"{name:15s} -> {FILES[name]}: {len(t)} points, t {t[0]:.1f}..{t[-1]:.1f} s, heating {on.size} / cooling {off.size}, "
          f"ΔT at t=0 {y[0]:.3f}, peak ΔT {y.max():.3f} at {t[y.argmax()]:.1f} s, last ΔT {y[-1]:.3f}")
