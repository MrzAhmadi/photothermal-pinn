"""Converts the Cu2-xSe hollow nanosphere curves of the Yang et al. 2024 Source Data (Nature Communications 15:7499,
doi 10.1038/s41467-024-51772-1, Figure 3) into CSV files in the format of real_data/. Raw samples are kept:
no interpolation, no smoothing, no fit.
Usage: python -I convert_yang2024.py <real_data dir>
Reads yang2024_source_data_fig3.xlsx."""
import csv
import hashlib
import os
import sys

import numpy as np
import openpyxl

d = sys.argv[1]
num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
HEAT = 300.0              # Methods: irradiated at 1 W/cm2 for 300 s, then cooled to room temperature (five cycles)

path = os.path.join(d, "yang2024_source_data_fig3.xlsx")
print("md5", hashlib.md5(open(path, "rb").read()).hexdigest())
wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
rows = {s: list(wb[s].iter_rows(values_only=True)) for s in ("Fig. 3d", "Fig. 3e", "Fig. 3g", "Fig. 3i")}


def block(r, c0, n):
    return np.array([x[c0:c0 + n] for x in r if len(x) >= c0 + n and all(num(v) for v in x[c0:c0 + n])], dtype=float)


def write(name, header, out):
    with open(os.path.join(d, name), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(out)


def check_on(T, label):
    # the laser is on from the first sample: the second sample is already more than 0.1 °C above the first
    assert T[1] - T[0] > 0.1, (label, T[:3])


# DS7a: Fig. 3i, five heating/cooling cycles, each given as its own time/temperature pair of columns
r = rows["Fig. 3i"]
assert r[1][:2] == ("Time (s)", "T (°C)") and r[2][1::2][:5] == ("1 cycle", "2 cycles", "3 cycles", "4 cycles", "5 cycles"), r[1:3]
a = block(r, 0, 10)
out = []
for c in range(5):
    t, T = a[:, 2 * c], a[:, 2 * c + 1]
    assert np.all(np.diff(t) > 0)
    check_on(T, c)
    tc = t - t[0]
    label = f"Cu2-xSe_HNS_1064nm_1Wcm2_cycle{c + 1}"
    out += [[label, f"{x:.0f}", f"{y - T[0]:.1f}", f"{y:.1f}", int(x < HEAT)] for x, y in zip(tc, T)]
    print(f"DS7a {label}: {len(t)} points, record time {t[0]:.0f}..{t[-1]:.0f} s, Tenv {T[0]}, "
          f"peak {T.max()} at {tc[T.argmax()]:.0f} s, T at t_off {T[tc == HEAT][0]}, last {T[-1]}")
write("yang2024_cu2xse_1064nm_cycles.csv", ["nanoparticle", "time_s", "delta_T_C", "T_C", "laser_on"], out)

g = block(rows["Fig. 3g"], 0, 2)
print("Fig. 3g equals cycle 1 except the first sample:", np.array_equal(g[1:, 1], a[1:, 1]), "| first samples", g[0, 1], a[0, 1])

# DS7b: Fig. 3d, four power densities; DS7c: Fig. 3e, water and three concentrations (300 s heating, no cooling)
for sh, fname, head, prefix in (("Fig. 3d", "yang2024_cu2xse_1064nm_powers.csv",
                                 ("1.0 W cm−2", "0.8 W cm−2", "0.6 W cm−2", "0.4 W cm−2"), "Cu2-xSe_HNS_1064nm_"),
                                ("Fig. 3e", "yang2024_cu2xse_1064nm_concentrations.csv",
                                 ("H2O", "20 μg mL−1", "40 μg mL−1", "80 μg mL−1"), "Cu2-xSe_HNS_1064nm_1Wcm2_")):
    r = rows[sh]
    assert r[1][:2] == ("Time (s)", "T (°C)") and r[2][1:5] == head, (sh, r[1:3])
    b = block(r, 0, 5)
    assert np.all(np.diff(b[:, 0]) > 0) and b[0, 0] == 0
    out = []
    for c, name in enumerate(head, 1):
        T = b[:, c]
        if name != "H2O":
            check_on(T, name)
        label = prefix + ("water" if name == "H2O" else name.replace(" W cm−2", "Wcm2").replace(" μg mL−1", "ugml"))
        out += [[label, f"{x:.0f}", f"{y - T[0]:.1f}", f"{y:.1f}", 1] for x, y in zip(b[:, 0], T)]
        print(f"{sh} {label}: {len(T)} points, Tenv {T[0]}, peak {T.max()} at {b[T.argmax(), 0]:.0f} s, last {T[-1]}")
    write(fname, ["nanoparticle", "time_s", "delta_T_C", "T_C", "laser_on"], out)

d3, e3 = block(rows["Fig. 3d"], 0, 5), block(rows["Fig. 3e"], 0, 5)
print("Fig. 3d 1.0 W/cm2 equals Fig. 3e 80 ug/mL:", np.array_equal(d3[:, 1], e3[:, 4]),
      "| cycle 1 heating equals Fig. 3d 1.0 W/cm2 except the first sample:", np.array_equal(a[1:76, 1], d3[1:, 1]))
