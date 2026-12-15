# Days 8-10: charts, checks and write-up

The write-up lives in the Claude Doc **"Ultrafine particles on the olfactory
region: five Delhi exposure scenarios"**. This folder holds the analysis behind
the two charts that the Day 4-7 outputs did not already contain.

## Verification run (15 December 2026)

- `python3 model/checks.py` - all checks pass.
- `python3 model/run_model.py` - every file in `model/outputs/`
  reproduces byte for byte.

A second, deeper verification pass followed on the same day: every citation
re-read against its source, every assumption re-checked, and the corrections
applied. See `VERIFICATION.md` at the top level. The central results did not
move; the provenance labels, two source descriptions and the cook's uncertainty
band did.

## What this folder adds

`uncertainty.py` runs three things the Day 4-7 thread flagged but did not run.

**1. The pure nose-breather assumption, on every scenario and every cell** -
not just the two reference cases in `model/outputs/sensitivity.csv`.
Result: it changes only the cycle-rickshaw puller, who is the only scenario
above the 35 L/min oro-nasal switch point. His deposition doubles, and on a
winter working day he goes from 7.54e7 to 1.51e8 particles, overtaking the
construction worker's 1.22e8 to become the most exposed outdoor worker.
Finding 1 of the write-up is therefore a statement about normal nasal
augmenters, not about everyone.

**2. Garcia's Models 1B and 1C as a geometry band.** Garcia et al. 2015 publish
only one set of fitted coefficients, for Model 1A, so 1B and 1C cannot be run
directly. The paper does state that olfactory deposition is about 0.50x in
Model 1B (5.6 cm2 olfactory area) and about 2.0x in Model 1C (22.0 cm2), and
that over 10-100 nm it is "nearly proportional to olfactory surface area".
Those ratios are applied here as a multiplicative band. The paper also notes
the relationship is super-proportional at the smallest sizes (1 nm deposition
in 1C is 3.3x 1A), so the upper arm is if anything conservative. This closes
the third open item from Days 4-7.

**3. A combined band on the annual total**: geometry (x0.50-x2.00) x inhalation
flow multiplier (x0.90-x1.14) x mode GSD (x0.96-x1.05), plus the kitchen
concentration range (x0.53-x3.00) for the cook alone. *(The kitchen lower bound
was x0.24 until December 2026, when the Monkkonen figure it rested on turned out
to be a non-cooking baseline rather than a during-cooking mean. The cook's annual
span narrowed from 69x to 31x as a result.)* The band does **not** include the
sub-10 nm kitchen mode, which on its own would be worth x10 to x21 on the cook;
that bound is in `model/outputs/sensitivity.csv`, deliberately kept out of the
band so it cannot be mistaken for a symmetric uncertainty. Annual totals here use
each scenario's season-mean daily figure x 365, which weights the five seasons
equally; the Day 4-7 daily file annualises each season separately.

## Files

| File | What it holds |
|---|---|
| `uncertainty.py` | The script. Imports the Day 4-7 model directly; changes nothing in it. |
| `outputs/breathing_route_by_cell.csv` | All five scenarios x season x time of day, under all three ICRP breather types |
| `outputs/breathing_route_daily.csv` | The same, per working day and per year |
| `outputs/nose_breather_effect.csv` | Baseline vs pure nose-breather, with the ratio |
| `outputs/geometry_band_by_cell.csv` | Per-hour deposition under Garcia Models 1B, 1A and 1C |
| `outputs/annual_uncertainty_band.csv` | Central, low and high annual totals per scenario |

## Charts in the write-up

| Chart | Source data |
|---|---|
| Bridge: traffic policeman to rickshaw puller | `model/outputs/olfactory_deposition_by_cell.csv`, winter morning rush |
| Deposition against particle number, by season | `data/delhi_pn_by_season.csv` + the by-cell file |
| Annual totals with uncertainty bands | `outputs/annual_uncertainty_band.csv` |
| Deposition efficiency against diameter | `model/outputs/deposition_efficiency_curves.csv` |

## Still open

In descending order of value:

1. Measure the sub-10 nm end of real kitchen air. This is now the largest open
   question in the project, worth x10-x21 on the cook, and it displaced the
   kitchen concentration from first place.
2. Digitise Gani et al. Figure 3, which replaces 9 interpolated concentrations
   and 4 upper bounds with measured values.
3. Find or measure a number size distribution in an Indian solid-fuel kitchen.
4. Obtain ICRP 66 itself. Its Table 11 has now been read in a reproduction that
   names it (HPA-RPD-023 Table 11), which is better than before but still
   secondary.
5. Get roadside rather than campus concentrations for the traffic-exposed
   scenarios. Gani's site is about 150 m from an arterial road and the authors
   describe it as not a traffic hotspot.
