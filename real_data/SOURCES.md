# Real Data Sources

---

## 1 · Methodology — digitisation

All temperature–time curves were digitised from open-access (CC BY 4.0) journal figures with a
Python script (Pillow + NumPy), written with the assistance of Claude (Anthropic).

### Pipeline steps

1. **Paper discovery** — PubMed Central (PMC) search for articles that report full heating
   **and** cooling phases under CW laser irradiation of gold nanoparticles, with both phases in one
   figure and a CC BY licence.

2. **Figure download** — the original figure image of each article (URLs below).

3. **Axis calibration** — linear fit to the pixel positions of the major tick marks
   (fit residual < 0.04 axis units). Figure-specific notes are listed per dataset.

4. **Curve extraction** — colour mask per curve with the legend masked out; for every pixel
   column, the centroid of the curve's pixels (on steep segments, the largest contiguous run).

5. **Time origin and switching times** — time is shifted so that the laser switches on at t = 0
   (last baseline sample before the rise); `T_env` is the median of the pre-switch-on baseline;
   `t_off` is the last sample before the temperature falls 0.3 °C below its running maximum,
   unless the protocol fixes it (Dataset 1: 900 s).

6. **Resampling** — linear interpolation onto a 10 s grid, separately for the heating and the
   cooling phase. **No smoothing and no model fit are applied.**

Before 2026-09-29, the files for Datasets 1–2 stored an ODE fit to the digitised points instead
of the points themselves, and Datasets 3–4 used an axis calibration anchored on an assumed peak
(64 °C at 25 min) instead of the tick marks. All four files were rebuilt with the pipeline above;
the old versions remain in the git history.

### Error estimates

| Source | Magnitude |
|--------|-----------|
| Line centroid / pixel size | ±0.05–0.13 °C, ±2.5–6.6 s (one pixel) |
| Axis calibration (tick-fit residual) | below one pixel (≤ 0.03 °C, ≤ 4.4 s) |
| Switch-on / switch-off time | ±1 pixel column (2.5–6.6 s) |
| Single-τ ODE misfit (whole-curve fit RMS) | 0.36–1.64 °C |

**Re-check (2026-10-04).** The figures were downloaded again from the image URLs below and all five curves were
re-digitised independently (tick-mark calibration, per-column colour centroid). Pixel sizes: Vikas Fig. 6(g)
0.066 °C and 6.30 s, Sánchez Fig. 6 0.134 °C and 6.57 s, Armenta-Gamez Fig. 4A 0.050 °C and 2.50 s per pixel;
tick-fit residuals stay below one pixel. The re-digitised curves match the CSV files with an RMS difference of
0.042 (DS1), 0.035 (DS2a), 0.034 (DS2b), 0.032 (DS3) and 0.023 °C (DS4); the largest single differences are
0.06–0.22 °C, with near-vertical switch-off segments excluded. The Armenta-Gamez switch-off falls at 25.4 min
(AuNR) and 24.2 min (AuNR@Si) on the figure axis and the switch-on at 3.0 and 3.3 min.

---

## 2 · Datasets

The fitted `a` and `τ` below are the whole-curve least-squares fit of the single-τ ODE, used as
the reference in the notebook (`REAL_DATASETS`).

### Dataset 1 — Vikas et al. 2023

**File:** `gnr_10x38_20ugml_NIR_laser.csv` (`time_s, delta_T_C, T_C, laser_on`)
**Source figure:** [Figure 6, panel (g)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9924363/) — PMC9924363
**Image:** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/b9e7/9924363/b060c3d23503/Beilstein_J_Nanotechnol-14-205-g007.jpg

| Parameter | Value |
|-----------|-------|
| Nanoparticle | GNR 10×38 nm |
| Concentration | 20 µg/mL (green curve) |
| Laser | 808 nm CW diode laser |
| y-axis | temperature change ΔT; `T_C = 25 + ΔT` (25 °C is a nominal offset) |
| t_off | 900 s (15 min; kink of all curves in the figure) |
| Points | 179 (10–1790 s) |
| Peak ΔT | 15.5 °C |
| Fitted a / τ | 0.0456 °C/s / 381 s (t_off/τ = 2.4) |

```bibtex
@article{vikas2023,
  author  = {Vikas and Kumar, Raj and Soni, Sanjeev},
  title   = {Concentration-dependent photothermal conversion efficiency of gold nanoparticles
             under near-infrared laser and broadband irradiation},
  journal = {Beilstein Journal of Nanotechnology},
  volume  = {14},
  pages   = {205--217},
  year    = {2023},
  doi     = {10.3762/bjnano.14.20},
  note    = {Open Access, CC BY 4.0. PMCID: PMC9924363.
             Data from Figure~6(g): GNR 10x38 nm, 808 nm laser, 20 ug/mL.}
}
```

---

### Dataset 2 — Sánchez López de Pablo et al. 2014

**File:** `gnr_10x41_peg_bare_808nm_2W.csv` *(two curves; column `nanoparticle`)*
**Source figure:** [Figure 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC4155392/) — PMC4155392
**Image:** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c84e/4155392/f5e6e60d99ac/1556-276X-9-441-6.jpg

| Parameter | B-GNR | PEG-GNR |
|-----------|-------|---------|
| Nanoparticle | GNR 10×41 nm (bare) | GNR 10×41 nm (PEG) |
| Concentration | 36 µg/mL (A_λ = 1) | 36 µg/mL (A_λ = 1) |
| Laser | 808 nm, 2.0 W CW | 808 nm, 2.0 W CW |
| Switch-on in the figure | 65.7 s (read from the PEG-GNR curve) | 65.7 s |
| t_off | 1799 s (≈ 30 min) | 1799 s |
| T_env | 25.47 °C | 25.34 °C |
| Points | 314 | 332 |
| Peak ΔT | 20.2 °C | 24.6 °C |
| Fitted a / τ | 0.0874 °C/s / 228 s (t_off/τ = 7.9) | 0.1149 °C/s / 220 s (t_off/τ = 8.2) |

The B-GNR baseline is hidden under the other curves, so its switch-on time is taken from the
PEG-GNR curve of the same figure. At the end of the record both cooling tails remain above the
initial baseline (by 1.2 °C and 2.0 °C); the water control also drifts up by about 0.6 °C.

```bibtex
@article{sanchez2014,
  author  = {S\'{a}nchez L\'{o}pez de Pablo, Cristina and
             Serrano Olmedo, Jos\'{e} Javier and
             Mina Rosales, Alejandra and
             Ram\'{i}rez Hern\'{a}ndez, Norma and
             del Pozo Guerrero, Francisco},
  title   = {A method to obtain the thermal parameters and the photothermal
             transduction efficiency in an optical hyperthermia device
             based on laser irradiation of gold nanoparticles},
  journal = {Nanoscale Research Letters},
  volume  = {9},
  number  = {1},
  pages   = {441},
  year    = {2014},
  doi     = {10.1186/1556-276X-9-441},
  note    = {Open Access, CC BY 4.0. PMCID: PMC4155392.
             Data from Figure~6: bare GNR and PEG-GNR, 10x41 nm, 808 nm, 2 W.}
}
```

---

### Dataset 3 — Armenta-Gamez et al. 2026 (AuNR)

**File:** `aunr_785nm_1p2Wcm2_pmc13028931.csv`
**Source figure:** [Figure 4A](https://pmc.ncbi.nlm.nih.gov/articles/PMC13028931/) — PMC13028931 (red curve)
**Image:** https://pub.mdpi-res.com/pharmaceutics/pharmaceutics-18-00310/article_deploy/html/images/pharmaceutics-18-00310-g004.png

| Parameter | Value |
|-----------|-------|
| Nanoparticle | AuNR (bare gold nanorods) |
| Concentration | 50 µg/mL |
| Laser | 785 nm, 1.2 W/cm² CW (spot diameter 5 mm) |
| Switch-on in the figure | 178.8 s |
| t_off | 1347 s (22.5 min by the figure's tick marks) |
| T_env | 23.85 °C |
| Points | 190 |
| Peak ΔT | 38.9 °C (T_peak = 62.8 °C) |
| Fitted a / τ | 0.1053 °C/s / 377 s (t_off/τ = 3.6) |

Figure notes: the x tick labelled "35" sits at the 30-min position (uniform tick spacing). The
article text states 25 min of irradiation and a 64 °C peak; the figure's own tick marks give
22.5 min and 62.8 °C, and the figure is used. The 25 min of the text is close to the switch-off time on the figure
axis (25.4 min), which starts about 3 min before switch-on. A uniform error in the time axis would rescale `a` and
`τ` alike and leave `t_off/τ`, all relative changes of `a` and all residuals unchanged.

```bibtex
@article{armentagamez2026,
  author  = {Armenta-Gamez, Annel and Pedroza-Montero, Alejandro and
             Tapia-Villasenor, Alejandra and Silva-Campa, Erika and Loro, Hector and
             Melendrez, Rodrigo and Aguila, Sergio A. and Santacruz-Gomez, Karla},
  title   = {Gold Nanorods Embedded in Mesoporous Silica for Photothermal Therapy
             and SERS Monitoring in T47D Breast Cancer Cells},
  journal = {Pharmaceutics},
  volume  = {18},
  number  = {3},
  pages   = {310},
  year    = {2026},
  doi     = {10.3390/pharmaceutics18030310},
  note    = {Open Access, CC BY 4.0. PMCID: PMC13028931.
             Data from Figure~4A: AuNR (red) and AuNR@Si (blue), 785 nm, 1.2 W/cm2.}
}
```

---

### Dataset 4 — Armenta-Gamez et al. 2026 (AuNR@Si)

**File:** `aunrsi_785nm_1p2Wcm2_pmc13028931.csv`
**Source figure:** same as Dataset 3 (blue curve)

| Parameter | Value |
|-----------|-------|
| Nanoparticle | AuNR@Si (gold nanorods in a mesoporous silica shell) |
| Concentration | 50 µg/mL |
| Laser | 785 nm, 1.2 W/cm² CW (spot diameter 5 mm) |
| Switch-on in the figure | 196.2 s |
| t_off | 1255 s (20.9 min by the figure's tick marks) |
| T_env | 24.15 °C |
| Points | 181 |
| Peak ΔT | 20.9 °C (T_peak = 45.0 °C) |
| Fitted a / τ | 0.0928 °C/s / 221 s (t_off/τ = 5.7) |

The curve shows a fast initial rise after switch-on and a fast drop of about 4 °C within 20 s
after switch-off, followed by a slower relaxation. Citation: `armentagamez2026` above.

---

### Dataset 5 — Paściak et al. 2021 (raw data, not digitised)

**Files:** `pasciak2021_au_sio2_532nm_top.csv`, `..._top_stirring.csv`, `..._front_stirring.csv`, `..._front.csv`
(`time_s, delta_T_C, T_C, laser_on, std_C`)
**Source:** the authors' data file on Zenodo, https://doi.org/10.5281/zenodo.6334826 (CC BY 4.0), sheet `Figure2a`
(Figure 2A of the article). The file is kept unchanged as `pasciak2021_data.xlsx`
(md5 `c4d5f8f0e0e324267111c1ddf2c9ab01`, the checksum listed on Zenodo). Converted with `convert_pasciak2021.py`.

These curves are the authors' own measured values, so the digitisation pipeline of Section 1 does not apply.
The conversion keeps the raw samples (no interpolation, no smoothing, no fit) and only (1) drops empty cells,
(2) drops the samples before the laser switch-on and shifts time so that the switch-on is at t = 0, and
(3) adds `T_C = 23 + delta_T_C`.

| Parameter | Value (from the article, Experimental Details) |
|-----------|-------|
| Nanoparticle | Au@SiO2, one batch for all four curves |
| Sample | 2 mL colloid in a quartz fluorescence cuvette (10 mm optical path), 2 cm height |
| Laser | 532 nm diode laser, 200 mW, mean power density 1.6 W/cm², spot 4 mm |
| Temperature | thermographic camera (FLIR T540), averaged over the whole visible sample area |
| Room | air-conditioned at 23 °C; `T_env = 23` is a nominal offset, the file gives the temperature increase |
| Switch-on | shutter opened 70 s after the recording started (→ t = 0) |
| t_off | 45 min of irradiation → 2700 s after switch-on; the data start to fall right after it |
| Cooling | recorded for the next 60 min |
| Sampling | about 1 s (a few steps of 0.13–0.2 s) |

| Label | Column in the file | Setup | Points | Peak ΔT |
|-------|-------------------|-------|--------|---------|
| DS5a | Top | camera above the sample, no stirring | 6290 | 5.25 °C |
| DS5b | Top Stirring | camera above the sample, magnetic stirring | 6287 | 4.90 °C |
| DS5c | Front Stirring | camera on the cuvette wall, magnetic stirring | 6573 | 4.78 °C |
| DS5d | Front | camera on the cuvette wall, no stirring | 6248 | 4.62 °C |

The figure caption calls the two camera positions "top" and "side view"; the file calls the second one "Front".
The `std` column of the file is copied as `std_C`; its meaning is not stated in the file.
The same sheet set also holds a droplet curve (`Figure2d`); it is not used, because its time column has repeated and
out-of-order time stamps and the article reports that the droplet shrinks by evaporation during the measurement.

```bibtex
@article{pasciak2021,
  author  = {Pa\'{s}ciak, Agnieszka and Pilch-Wr\'{o}bel, Aleksandra and Marciniak, {\L}ukasz and
             Schuck, P. James and Bednarkiewicz, Artur},
  title   = {Standardization of Methodology of Light-to-Heat Conversion Efficiency Determination
             for Colloidal Nanoheaters},
  journal = {ACS Applied Materials \& Interfaces},
  volume  = {13},
  number  = {37},
  pages   = {44556--44567},
  year    = {2021},
  doi     = {10.1021/acsami.1c12409},
  note    = {Open Access, CC BY 4.0. PMCID: PMC8461604.}
}
@dataset{pasciak2021data,
  author    = {Pa\'{s}ciak, Agnieszka and Pilch-Wr\'{o}bel, Aleksandra and Marciniak, {\L}ukasz and
               Schuck, P. James and Bednarkiewicz, Artur},
  title     = {Standardization of Methodology of Light-to-Heat Conversion Efficiency Determination
               for Colloidal Nanoheaters},
  publisher = {Zenodo},
  year      = {2021},
  doi       = {10.5281/zenodo.6334826},
  note      = {Dataset, CC BY 4.0.}
}
```

---

## 3 · a and k reported by the authors

Only numbers printed in the articles are listed (read 2026-12-16 from the PMC full texts and, for Dataset 5, the
supporting information). Where an article gives a time constant τ, k = 1/τ is computed here.

| Curve | a (°C/s) | k (1/s) | Source | Same curve as ours? |
|-------|----------|---------|--------|---------------------|
| DS1 | not reported | 0.0024 (slope of ln(ΔT/ΔT_max) during cooling, R² = 0.9995) | Vikas 2023, Table 1: 10×38 nm GNR, 20 µg/mL, laser | yes: same particle, concentration and laser. Our whole-curve fit gives k = 1/381 s = 0.00262 |
| DS2a, DS2b | not reported | not reported for the GNR curves | Sánchez 2014 | — |
| DS3, DS4 | not reported | not reported | Armenta-Gamez 2026 (gives only η = 90 % and 48 %, Table 1) | — |
| DS5a–DS5d | see the table below | see the table below | Paściak 2021, SI Table S2 | uncertain, see the note below |

Sánchez 2014 gives one related number that does **not** come from the GNR curves: a calibration with an electric
resistor in the same 500 µL volume gives the system time constant τ = 256.05 s (Table 1; k = 1/τ = 0.00391 1/s),
with thermal conductance C_d ≈ 0.051 W/K and thermal capacitance 13.06 J/K (text and Table 1).

**Dataset 5.** SI Table S2 gives, for each of three repeats per setup, the temperature rise dT, two time constants
(τ_decay from the cooling part, Roper's method; τ_rise from the heating part) and a (Wang's model, K/s per the article).
The k columns and the means are computed here from the printed values.

| Setup (label) | Run | dT (°C) | τ_decay (s) | τ_rise (s) | a (K/s) | k_cool = 1/τ_decay | k_heat = 1/τ_rise |
|---------------|-----|---------|-------------|------------|---------|--------------------|-------------------|
| Top (DS5a) | 1 | 5.87 | 591.7 | 545.7 | 0.01088 | 0.00169 | 0.00183 |
| | 2 | 5.98 | 584.8 | 544.9 | 0.01111 | 0.00171 | 0.00184 |
| | 3 | 6.04 | 588.2 | 568.0 | 0.01067 | 0.00170 | 0.00176 |
| | mean | 5.96 | 588.2 | 552.9 | 0.01089 | | |
| Top Stirring (DS5b) | 1 | 5.08 | 546.4 | 512.6 | 0.00999 | 0.00183 | 0.00195 |
| | 2 | 4.96 | 549.5 | 506.3 | 0.00985 | 0.00182 | 0.00198 |
| | 3 | 4.99 | 552.5 | 505.7 | 0.00996 | 0.00181 | 0.00198 |
| | mean | 5.01 | 549.5 | 508.2 | 0.00993 | | |
| Side Stirring (DS5c) | 1 | 4.83 | 574.7 | 598.6 | 0.00808 | 0.00174 | 0.00167 |
| | 2 | 4.67 | 581.4 | 552.7 | 0.00846 | 0.00172 | 0.00181 |
| | 3 | 4.70 | 595.2 | 561.8 | 0.00842 | 0.00168 | 0.00178 |
| | mean | 4.73 | 583.8 | 571.0 | 0.00832 | | |
| Side (DS5d) | 1 | 4.62 | 613.5 | 579.8 | 0.00808 | 0.00163 | 0.00172 |
| | 2 | 4.65 | 617.3 | 558.6 | 0.00842 | 0.00162 | 0.00179 |
| | 3 | 4.56 | 632.9 | 551.9 | 0.00830 | 0.00158 | 0.00181 |
| | mean | 4.61 | 621.2 | 563.4 | 0.00827 | | |

Notes on Dataset 5:
- In every row a equals dT/τ_rise within 1.4 %, so Wang's a is the heating rate of the linear law, the same meaning as our a.
- The two time constants of one run differ (in 11 of 12 runs τ_decay > τ_rise); the article states in its text that the
  heating and cooling time coefficients differ in all its experiments. Our linear law uses one k for both phases.
- **Same curves?** The peak ΔT of the data file agrees with the mean dT of the table for DS5d (4.615 vs 4.61 °C) and is
  close for DS5c (4.775 vs 4.73 °C), but it is lower for DS5b (4.898 vs 5.01 °C) and clearly lower for DS5a (5.253 °C,
  below all three runs, 5.87–6.04 °C). The article does not say whether the curves of Figure 2A are the mean of these
  runs or other runs, so these values are a reference for the setups, not the exact values of our curves.

---

## Files in this folder

| File | Description |
|------|-------------|
| `gnr_10x38_20ugml_NIR_laser.csv` | **Dataset 1** (Vikas 2023) — 179 points, 10 s grid |
| `gnr_10x41_peg_bare_808nm_2W.csv` | **Dataset 2** (Sánchez López de Pablo 2014) — B-GNR (314) + PEG-GNR (332) |
| `aunr_785nm_1p2Wcm2_pmc13028931.csv` | **Dataset 3** (Armenta-Gamez 2026) — AuNR, 190 points |
| `aunrsi_785nm_1p2Wcm2_pmc13028931.csv` | **Dataset 4** (Armenta-Gamez 2026) — AuNR@Si, 181 points |
| `pasciak2021_au_sio2_532nm_*.csv` | **Dataset 5** (Paściak 2021, raw data) — DS5a–DS5d, 6248–6573 points each |
| `pasciak2021_data.xlsx` | original data file of Dataset 5, as downloaded from Zenodo |
| `convert_pasciak2021.py` | conversion of `pasciak2021_data.xlsx` into the four CSV files |
