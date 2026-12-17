"""Converts the Pt nanoshell curves of the Wang et al. 2024 Source Data (Nature Communications 15:6362,
doi 10.1038/s41467-024-50557-w) into CSV files in the format of real_data/. Raw samples are kept: no interpolation,
no smoothing, no fit.
Usage: python -I convert_wang2024.py <real_data dir>
Reads wang2024_source_data_fig2.xlsx, wang2024_source_data_supp_fig12.xlsx and wang2024_source_data_supp_fig14a.xlsx."""
import csv
import hashlib
import os
import sys

import numpy as np
import openpyxl

d = sys.argv[1]
num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
RISE, DROP = 0.1, 0.3     # switch-on: last sample before T first exceeds the first sample by more than RISE °C
                          # switch-off (cycles): last sample before T falls more than DROP °C below its running maximum


def sheet(name, title):
    path = os.path.join(d, name)
    print(name, "md5", hashlib.md5(open(path, "rb").read()).hexdigest())
    return list(openpyxl.load_workbook(path, data_only=True, read_only=True)[title].iter_rows(values_only=True))


def block(rows, c0, n):
    return np.array([r[c0:c0 + n] for r in rows if len(r) >= c0 + n and all(num(v) for v in r[c0:c0 + n])], dtype=float)


def switch_on(T):
    return int(np.argmax(T - T[0] > RISE)) - 1


def fmt(v, nd):
    return f"{v:.{nd}f}"


def write(path, header, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


# DS6a: Figure 2f, "Whole period" (heating and cooling) and "Cooling period" (the authors' own cooling part)
rows = sheet("wang2024_source_data_fig2.xlsx", "Figure 2f")
assert rows[1][1] == "Whole period" and rows[1][3] == "Cooling period", rows[1]
assert rows[2][1:5] == ("Time (s)", "Temperature (℃)", "Time (s)", "Temperature (℃)"), rows[2]
whole, cool = block(rows, 1, 2), block(rows, 3, 2)
t, T = whole[:, 0], whole[:, 1]
assert np.all(np.diff(t) > 0)
k = [i for i in range(len(T) - len(cool) + 1) if np.array_equal(T[i:i + len(cool)], cool[:, 1])]
assert len(k) == 1, k                     # the cooling part sits once inside the whole record
i0 = switch_on(T)
T_ENV, T_OFF = T[0], t[k[0]] - t[i0]     # laser off where the authors' cooling part starts
t, T = t[i0:] - t[i0], T[i0:]
write(os.path.join(d, "wang2024_ptshell_1064nm_heat_cool.csv"), ["time_s", "delta_T_C", "T_C", "laser_on"],
      [[fmt(a, 0), fmt(b - T_ENV, 2), fmt(b, 2), int(a < T_OFF)] for a, b in zip(t, T)])
print(f"DS6a: {len(t)} points, switch-on at {i0} s of the figure, t_off {T_OFF:.0f} s, Tenv {T_ENV}, "
      f"peak {T.max()} at {t[T.argmax()]:.0f} s, last {T[-1]} at {t[-1]:.0f} s")

# DS6b: Supplementary Fig. 14a, five irradiation cycles in one record
rows = sheet("wang2024_source_data_supp_fig14a.xlsx", "Supplementary Fig. 14a")
assert rows[1][1:3] == ("Time (s)", "Temperature (℃)"), rows[1]
a = block(rows, 1, 2)
t, T = a[:, 0], a[:, 1]
assert np.array_equal(t, np.arange(len(t)))   # 1 s steps from 0, so a sample index equals its time in s
i0 = switch_on(T)
T_ENV = T[0]
on, off, i = [i0], [], i0
while True:
    run = np.maximum.accumulate(T[i:])
    j = np.argmax(T[i:] < run - DROP)
    if j == 0:
        break
    off.append(i + j - 1)                 # last sample before the fall
    run = np.minimum.accumulate(T[off[-1]:])
    j = np.argmax(T[off[-1]:] > run + DROP)
    if j == 0:
        break
    seg = T[off[-1]:off[-1] + j]
    on.append(off[-1] + int(np.argmin(seg)))   # lowest sample before the rise
    i = on[-1]
assert len(on) == 5 and len(off) == 5, (on, off)
laser = np.zeros(len(t), dtype=int)
cyc = np.zeros(len(t), dtype=int)
for n, (p, q) in enumerate(zip(on, off), 1):
    laser[p:q] = 1                        # as in DS6a: the switch-off sample itself has laser_on = 0
    cyc[p:] = n
t, T, laser, cyc = t[i0:] - t[i0], T[i0:], laser[i0:], cyc[i0:]
write(os.path.join(d, "wang2024_ptshell_1064nm_cycles.csv"), ["time_s", "delta_T_C", "T_C", "laser_on", "cycle"],
      [[fmt(a_, 0), fmt(b - T_ENV, 2), fmt(b, 2), l, c] for a_, b, l, c in zip(t, T, laser, cyc)])
print(f"DS6b: {len(t)} points, Tenv {T_ENV}, switch-on (s) {[int(x - i0) for x in on]}, "
      f"switch-off (s) {[int(x - i0) for x in off]}, peak {T.max()}, last {T[-1]} at {t[-1]:.0f} s")

# DS6c: Supplementary Fig. 12, heating at six power densities (600 s, no cooling)
rows = sheet("wang2024_source_data_supp_fig12.xlsx", "Supplementary Fig. 12")
assert rows[1][1:3] == ("Time (s)", "Temperature (℃)"), rows[1]
names = rows[2][2:8]
assert names == ("0.25 W/cm2", "0.5 W/cm2", "0.75 W/cm2", "1 W/cm2", "1.25 W/cm2", "1.5 W/cm2"), names
a = block(rows, 1, 7)
assert np.all(np.diff(a[:, 0]) > 0)
out = []
for c, name in enumerate(names, 1):
    t, T = a[:, 0], a[:, c]
    i0 = switch_on(T)
    label = "PtNP-shell_1064nm_" + name.replace(" W/cm2", "Wcm2")
    for x, y in zip(t[i0:] - t[i0], T[i0:]):
        out.append([label, fmt(x, 0), fmt(y - T[0], 2), fmt(y, 2), 1])
    print(f"DS6c {label}: {len(t) - i0} points, switch-on at {int(t[i0])} s of the figure, Tenv {T[0]}, "
          f"peak {T.max()} at {int(t[T.argmax()] - t[i0])} s, last {T[-1]}")
write(os.path.join(d, "wang2024_ptshell_1064nm_powers.csv"), ["nanoparticle", "time_s", "delta_T_C", "T_C", "laser_on"], out)
