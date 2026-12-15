# Verification pass

**Pollutants' Journey from Nose to Brain — 15 December 2026.**

Every citation, assumption and number in this repository was re-read against its
primary source, and the model and its checks were re-run from a clean copy.

**Outcome in one line:** the structure held and the central results did not move,
but **six claims were wrong or overstated**, **one substantive omission** was
found and quantified, and **one sensitivity sweep had been silently inert**.
Everything below is either fixed in the files or recorded here as unresolved.

---

## 1. Reproduction

| Check | Result |
|---|---|
| `python3 model/checks.py` | All checks pass |
| `python3 model/run_model.py` on the unmodified repository | Every one of the six output files reproduces **byte for byte** |
| `python3 analysis/uncertainty.py` on the unmodified repository | All five output files reproduce **byte for byte** |

The model is deterministic and writes no timestamps, so byte-identical output is
a meaningful test rather than a coincidence.

## 2. Citations

All eleven cited works exist, and every one was located and read. Nine are
confirmed accurate as cited; two were misdescribed.

| Source | Status |
|---|---|
| Garcia et al. 2015, *Inhal. Toxicol.* 27(8):394–403 | **Confirmed in full.** Equations, all seven coefficients, all seven standard errors, Table 1 diffusivities, the three olfactory areas (5.6 / 11.2 / 22.0 cm²), total nasal area 201.6 cm², the six stated deposition values, and the 1B/1C geometry ratios all match |
| Gani et al. 2020, *ACP* 20:8533–8549 | **Confirmed**, with two attribution errors found — see §3.1. All 15 fitted mode diameters, all five seasonal means, all five hourly ranges, the UFP fractions and the 17,200 / 52,500 cm⁻³ extremes match exactly |
| ICRP 66 Table 11, via HPA-RPD-023 Table 11 | **Confirmed.** All twelve nasal-fraction values match; the report names ICRP 66 Table 11 as its source; Niinimaa switch point confirmed at 2.1 m³/h |
| US EPA Exposure Factors Handbook 2011, Ch. 6 | **Confirmed.** Every Table 6-2 value matches. One label corrected — see §3.3 |
| ICRP 66 reference ventilation rates | **Confirmed and re-sourced** — see §3.4 |
| Balakrishnan et al. 2013, *Environ. Health* 12:77 | **Confirmed.** 609 µg/m³ is the measured mean 24-h kitchen-area PM2.5 (95% CI 547–671). Full citation added |
| Mönkkönen et al. 2005, *STOTEN* 347:131–147 | **Misdescribed** — see §3.5 |
| Tiwari et al. 2014, *APR* 5:145–150 | Citation and findings confirmed; one claim **withdrawn** — see §3.6 |
| Shen et al. 2017, *ES&T* 51:6522–6532 | Citation confirmed; one claim **softened** — see §3.7 |
| Jathar et al. 2020, *AS&T* 54(10):1231–1243 | **Confirmed**, and revealed a major omission — see §4 |
| Oberdörster et al. 2004 · Maher et al. 2016 | Added during this pass as motivating background; both confirmed |

## 3. What was wrong, and what was done

### 3.1 Winter's peak hour was on the wrong side of the day

`delhi_pn_by_season.csv` recorded the winter maximum of 77,500 cm⁻³ at **08:00**,
and `delhi_pn_by_season_timeofday.csv` assigned that value to the winter morning
rush labelled `measured`. Gani et al. §3.1 states the winter maximum occurs at
the **21:00 evening peak**; 08:00 is named as a peak hour but no value is given
for it.

Summer midday was labelled `measured` at 54,200 cm⁻³ on the basis of an 11:00
peak, but the paper names 08:00, 11:00 **and** 21:00 as summer peak hours without
saying which holds the maximum.

**Fixed.** `hour_of_max` corrected; a `peak_hours_stated` column added. Four cells
— winter, spring and autumn morning rush, and summer midday — are now
`estimated_upper_bound`: the paper names a peak *hour* for that window but states
no value, so the season's maximum is assigned there as a bound. The counts change
from "11 interpolated, 9 measured" to **7 measured, 4 upper bounds, 9
interpolated**, and the number of fully measured ambient cells drops from 5 to 4.

Note the direction: keeping the season maximum in the morning rush biases winter
and spring **high**, which runs *against* this project's own Finding 2. The bias
is conservative with respect to the conclusion it could affect.

### 3.2 The kitchen comparison was wrong in both halves

`model/README.md` claimed the kitchen was "the single largest per-hour exposure,
at about twice the worst outdoor hour".

It is neither. The cook's 2.81×10⁷ particles/hour is **0.94×** the worst single
outdoor hour (construction worker, summer morning rush, 2.99×10⁷). What is true
is that hers is the highest rate when each scenario is averaged over the hours it
actually works: 2.81×10⁷ against the construction worker's 2.09×10⁷, a factor of
**1.35**. **Fixed** in `model/README.md` and stated correctly in the top-level
README.

### 3.3 One EPA row carried a label the handbook does not use

`breathing_rates.csv` had a long-term row for "adults 31 to <51". EPA Table 6-1
lists 31–<41 and 41–<51 as separate rows, both 16.0 m³/day. **Fixed** by
splitting the row. The value was right; the label was not.

Separately, a `BfS_Germany` row carried no retrievable citation and no scenario
used it. **Removed.**

### 3.4 The ICRP ventilation rates were cited through a weaker source than
necessary

They were taken from a table in *Radioprotection* (2019). The same values appear
in **HPA-RPD-023 Table 8**, which attributes them to **ICRP Publication 66
Table B.15** — naming the primary table, and in a document this project already
relies on and could read directly. **Re-sourced.** Values unchanged.

### 3.5 Mönkkönen et al. was quoted as a range that does not exist in it

The project stated "number concentrations during cooking of 24,000–101,000 cm⁻³
(1-hour)". The paper contains no such range. **24,000 cm⁻³ is the Mysore LPG mean
*outside* cooking periods**, and 101,000 cm⁻³ is the Nagpur one-hour maximum — a
different city and a different averaging method. The actual during-cooking
one-hour means are **53,100 cm⁻³ (LPG)** and **72,800 cm⁻³ (kerosene)**, with
one-minute peaks above 300,000 cm⁻³.

**Fixed, and it moved a number.** `KITCHEN_PN_RANGE_CM3`'s lower bound was 2.4e4
— a *non-cooking baseline in a clean-fuel home*, which is not a credible floor
for a solid-fuel kitchen in use. Raised to **5.3e4**, the lowest measured
during-cooking one-hour mean. The cook's annual uncertainty band narrows from a
69× span to a **31×** span. Her central estimate is unchanged.

### 3.6 Withdrawn: "Tiwari et al. 2014 — laboratory burns, not a kitchen"

The abstract does not say whether the aerosol was generated in a laboratory burn
or measured in a kitchen, and the full text is behind ScienceDirect's block on
automated fetching. The title implies controlled generation. **Claim withdrawn**
and flagged as unconfirmed in `indoor_cooking_scenario.json`. **Unresolved.**

### 3.7 Softened: "Shen et al. 2017 — solid fuels 73–88 % below 30 nm"

The reachable abstract gives only **13–88 % across all eleven systems**. The
per-fuel figures in `indoor_cooking_scenario.json` could not be re-verified. They
are *consistent* with the overall range — LPG at 13 and solid fuel at 88 sit
exactly at its two ends, which is good circumstantial support — but they are now
flagged `unverified` in that file. **Partly unresolved.**

## 4. The omission that matters most

**Jathar et al. 2020 fit solid-fuel cookstove emissions as two modes, and this
model uses only one of them.**

The paper's fit is GM 60 nm / GSD 3 **plus a sub-10 nm mode at GM 1 nm / GSD 2**,
with the small mode carrying **1× to 10×** the large mode's particle number.
`data/indoor_cooking_scenario.json` recorded that correctly. The `KITCHEN_MODES`
construction in `parameters.py` then kept only the larger mode, re-cast as
30 nm / 100 nm for aged indoor air — and **nothing in the repository recorded
that the sub-10 nm mode had been dropped.**

It matters more than anything else in the project, because olfactory deposition
peaks at 1–2 nm. Substituting Jathar's own pair:

| Kitchen size distribution | Size-integrated olfactory efficiency | Ratio |
|---|---:|---:|
| Current construction, 30 / 100 nm | 3.91×10⁻⁴ | 1.00× |
| Jathar 60 nm mode alone | 4.43×10⁻⁴ | 1.13× |
| Jathar 60 nm + 1 nm mode at 1× number | 3.96×10⁻³ | **10.1×** |
| Jathar 60 nm + 1 nm mode at 10× number | 8.23×10⁻³ | **21.1×** |

That is larger than every other uncertainty in the project combined, and it runs
in one direction only.

**It has not been moved into the central case, deliberately.** Jathar measured
*at the stove*. Sub-10 nm particles coagulate and deposit within minutes, and
kitchen air has minutes to hours to age before it is breathed, so some of that
mode is certainly gone — which is precisely why the project's construction has an
aged 100 nm mode. How much survives to breathing height is **unknown, and nobody
has measured it.**

Both bounds now run in `model/outputs/sensitivity.csv` under the parameter
`KITCHEN_MODES`, and are **excluded from the uncertainty band** in
`annual_uncertainty_band.csv` so they cannot be read as a symmetric uncertainty.
Measuring the sub-10 nm end of real kitchen air is now the highest-value open
item in the project, ahead of digitising Gani's Figure 3.

## 5. Code defects found

**A sensitivity sweep was silently inert.** `write_sensitivity` in `run_model.py`
built the particle-size grid once, outside the parameter override, so the
`SIZE_GRID_MIN_NM` sweep reused it. All three values returned a ratio of exactly
`1.0` — the file reported, in effect, that the grid's lower cut-off made no
difference, when in fact the sweep was never applied.

**Fixed:** `deposit()` now rebuilds the grid inside the override. The original
conclusion survives — truncating at 10 nm instead of 3 nm loses 2 % of ambient
deposition and 9 % of the kitchen's, and extending to 1 nm changes nothing — but
the old rows were evidence of nothing, and a sweep that cannot fail is worse than
no sweep.

**Undocumented: the third fitted mode is ignored in three cells.** Gani fits
three modes in autumn morning rush (35 / 120 / 234 nm), monsoon midday
(27 / 90 / 177 nm) and monsoon evening rush (27 / 76 / 203 nm); the model reads
only the first two. All dropped modes are above 170 nm, where olfactory
deposition efficiency is below 0.006 %, so the effect is negligible — but it was
an omission rather than a decision. **Now documented** in `model/README.md` and
`data/NOTES.md`; left unchanged.

## 6. Claims checked and upheld

Not everything was wrong. These were checked and stand:

- **Garcia's equations were never actually "reconstructed" incorrectly.** The
  repository described them as reconstructed because the exponent signs had not
  survived text extraction. Read from the full text, the published form divides
  by `Q` — exactly as implemented. The description has been upgraded from
  *reconstructed* to *verified*, which removes a soft spot rather than adding one.
- **"About 59 % more deposition in spring and summer than winter."** Correct for
  the light-activity outdoor workers on an hours-weighted basis (ratios 1.586 and
  1.608). It varies by scenario — 1.37 for the rickshaw puller, 1.90 for the
  construction worker — so the basis is now stated wherever the figure appears.
- **The hourly averages quoted for the cook, construction worker and traffic
  policeman** (2.8 / 2.1 / 1.3 ×10⁷) are hours-weighted means over the windows
  each actually works. Confirmed against the CSVs; the basis is now stated.
- **"×4.2 the air, ×1.05 the deposition"**, the 0.011 % vs 0.022 % efficiencies,
  the 0.59 % efficiency at 3 nm, the 0.003 % at 300 nm, the factor-of-2.1 spread
  across outdoor workers, and the ×2.00 nose-breather effect on the rickshaw
  puller all reproduce from the committed outputs.
- **Every internal consistency check in `data/NOTES.md`** — each cell inside its
  season's measured hourly range, each absolute UFP concentration inside the
  paper's measured hourly UFP range, each m³/min to m³/h conversion — re-run and
  still passing.

## 7. Unresolved

Recorded honestly rather than papered over:

1. **How much of the sub-10 nm cookstove mode survives to breathing height.**
   Worth ×10–×21 on the cook. Nobody has measured it. §4.
2. **ICRP Publication 66 itself.** Finding 1 turns on one number read from a
   reproduction. The reproduction now names its source table, which is better
   than before, but it is still secondary.
3. **Tiwari et al. 2014's per-fuel table and its measurement setting.** Behind a
   publisher block. §3.6.
4. **Shen et al. 2017's per-fuel F30 values.** Not re-verifiable from the
   reachable abstract. §3.7.
5. **Gani et al. Figure 3.** Still not digitised; 13 of 20 concentration cells
   remain interpolations or upper bounds.
6. **Roadside versus campus concentrations.** Gani's site is ~150 m from an
   arterial road and described by its authors as not a traffic hotspot. The
   traffic policeman and rickshaw puller are modelled on air almost certainly
   cleaner than what they breathe. One-sided, and no band covers it.
7. **The translocation step.** Deposition on the olfactory epithelium is not a
   dose to the brain, and this project does not estimate the fraction that
   travels onward. Out of scope by design, not an oversight — but it is the
   reason none of these numbers is a health effect.

## 8. What did not change

The deposition physics, the breathing-route model, all five scenarios, every
central estimate in `olfactory_deposition_by_cell.csv` and
`olfactory_deposition_daily.csv`, and all three findings. The corrections above
touch provenance labels, two source descriptions, one uncertainty bound and one
inert code path. That the central numbers survived a full re-derivation is the
main positive result of this pass.
