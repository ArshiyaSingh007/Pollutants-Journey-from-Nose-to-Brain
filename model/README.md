# Days 4–7: the olfactory deposition model

A Python model estimating how many ultrafine particles from Delhi's air deposit
on the olfactory region of the nose — the small patch of epithelium that is the
only direct physical route from inhaled air to the brain.

Run it:

```
cd model
python3 checks.py      # verifies the implementation against the source papers
python3 run_model.py   # writes outputs/
```

Needs numpy and pandas. Reads `../data/`. Writes `outputs/`.

## Files

| File | What it is |
|---|---|
| `parameters.py` | Every adjustable assumption, each with a provenance note. Edit here. |
| `olfactory_model.py` | The physics: Garcia's deposition correlations, size distributions, breathing route. Pure functions, importable. |
| `run_model.py` | Loads the Day 2–3 data, runs the five scenarios, writes the result tables. |
| `checks.py` | Self-checks against published values. Re-run after changing a parameter. |
| `outputs/olfactory_deposition_by_cell.csv` | **Main result.** One row per scenario × season × time of day. |
| `outputs/olfactory_deposition_daily.csv` | Per working day and per year, by scenario × season. |
| `outputs/deposition_efficiency_curves.csv` | Deposition efficiency vs particle diameter at each scenario's flow. For the Day 8 charts. |
| `outputs/size_distributions_used.csv` | The size distribution the model used in each cell. |
| `outputs/sensitivity.csv` | One-at-a-time sweep of the estimated parameters. |
| `outputs/run_manifest.json` | Every parameter and source used in the run. |

## The calculation

For one worker in one season × time-of-day cell:

```
  particle number concentration        Gani et al. 2020 (Day 2–3 files)
x size distribution shape              Gani fitted modes + assumed GSD
x olfactory deposition efficiency      Garcia et al. 2015, Eqs 1–3
x fraction of air breathed nasally     ICRP Publication 66
x minute ventilation                   US EPA Exposure Factors Handbook
= particles deposited on the olfactory region per hour
```

### Garcia et al. 2015

Garcia GJM, Schroeter JD, Kimbell JS, *Olfactory deposition of inhaled
nanoparticles in humans*, Inhalation Toxicology 27(8):394–403, 2015. CFD in a
CT-derived human nasal geometry, 1–100 nm particles, 15 / 22.5 / 30 L/min.

```
Eq 1   η   = 1 − exp(−28.3 · Dp^0.659 / Q^0.502)       total nasal deposition
Eq 2   F0  = 0.046 · exp(−19 · Dp^0.42 / Q^0.60)       olfactory share of what deposits
Eq 3   ηO  = F0 · η                                    olfactory deposition efficiency
```

Dp is the particle diffusion coefficient in cm²/s, Q the steady inhalation flow
in L/min.

**Verified 15 December 2026.** An earlier version of this file described these
equations as *reconstructed*, because the exponent signs had not survived text
extraction. They have since been read directly from the paper's full text at
[PMC4745908](https://pmc.ncbi.nlm.nih.gov/articles/PMC4745908): the published
form divides by Q, exactly as implemented, and the coefficients and their
standard errors match `parameters.py` term for term. `checks.py` independently
verifies them against six deposition values the paper states in its own text —
η = 65 % at 1 nm, 4 % at 13 nm and 0.3 % at 100 nm, and ηO = 0.93 % at 2 nm,
0.46 % at 5 nm and ~0.01 % at 100 nm — and all six reproduce. We use Model 1A
(olfactory area 11.2 cm², 5.6 % of the nasal surface).

The headline shape: **olfactory deposition peaks at about 1 % for 1–2 nm
particles and falls roughly a hundredfold by 100 nm.** It is diffusion-driven,
so the smallest particles dominate and anything above ~100 nm barely matters.

### Breathing route — the Day 2–3 open item, now closed

The brief flagged nasal versus oral breathing as the main gap, because
olfactory deposition only happens on air that goes through the nose. We found
the ICRP 66 values, reproduced in Table 11 of the UK HPA report HPA-RPD-023
(we still could not reach ICRP 66 itself, but this is a direct reproduction
with the citation):

| Activity level | Normal nasal augmenter | Mouth breather | Nose breather |
|---|---|---|---|
| Sleep | 100 % | 70 % | 100 % |
| Sitting | 100 % | 70 % | 100 % |
| Light exercise | 100 % | 40 % | 100 % |
| Heavy exercise | **50 %** | 30 % | 100 % |

The same report notes that the normal augmenters in Niinimaa et al. switched to
oro-nasal breathing at about 2.1 m³/h — 35 L/min, matching the switch point the
brief named. The model's default is the normal nasal augmenter: fully nasal up
to 35 L/min, falling linearly to 0.50 at 50 L/min (ICRP's heavy-exercise
anchor), flat above. Change `BREATHER_TYPE` in `parameters.py` to swap between
the three columns; the anchor points themselves are editable in the same place.

This matters: the rickshaw puller at 50 L/min sits exactly on ICRP's heavy
exercise row, so half his air bypasses the nose entirely.

### Minute ventilation vs inhalation flow

Garcia's Q is a steady inspiratory flow, and he calls 15 L/min "resting" —
resting minute ventilation is about 7.5 L/min, so Q ≈ 2 × minute ventilation
(inhalation occupies about half the breath cycle). `INHALATION_FLOW_MULTIPLIER`
is that factor, default 2.0. Changing it between 1.5 and 2.5 moves every result
by about ±14 %.

## Results

Olfactory deposition, particles per hour of exposure, averaged over times of day:

| Scenario | Winter | Spring | Summer | Monsoon | Autumn |
|---|---|---|---|---|---|
| indoor_cook *(estimated inputs)* | 2.8e7 | 2.8e7 | 2.8e7 | 2.8e7 | 2.8e7 |
| construction_worker | 1.5e7 | 2.2e7 | 2.1e7 | 1.5e7 | 9.6e6 |
| cycle_rickshaw_puller | 1.1e7 | 1.5e7 | 1.5e7 | 1.1e7 | 6.7e6 |
| traffic_police | 1.0e7 | 1.4e7 | 1.4e7 | 1.0e7 | 6.4e6 |
| street_vendor | 1.0e7 | 1.4e7 | 1.4e7 | 1.0e7 | 6.4e6 |

Per working day, winter: construction worker 1.2e8, street vendor 1.1e8,
traffic police 8.9e7, indoor cook 8.4e7, rickshaw puller 7.5e7 particles.
Annualised, every outdoor scenario lands in the range 1.6e10 to 8.7e10
particles per year on roughly 11 cm² of epithelium.

Three findings worth carrying into Days 8–10:

**1. Harder work does not mean more particles on the olfactory region.** The
rickshaw puller breathes 4.2× as much air as the traffic policeman and ends up
with about 5 % more deposition per hour (1.26e7 vs 1.20e7 in the winter morning
rush). Two effects cancel the extra air: half of it goes through his mouth at
50 L/min, and deposition efficiency itself falls with flow rate (0.011 % vs
0.022 %) because faster air gives particles less time to diffuse to the wall.
This result is entirely a consequence of the ICRP 66 parameter, so it is the
first thing to test in sensitivity analysis — under the `nose_breather`
assumption his deposition doubles and he becomes the most exposed outdoor
worker.

**2. The seasonal ordering is not the pollution ordering.** Spring and summer
give more olfactory deposition per hour than winter, even though winter has the
highest particle number (52,500 vs 49,000 cm⁻³). Warm-season aerosol is
younger and smaller — fitted ultrafine modes of 19–30 nm against winter's
26–39 nm — and the deposition curve rewards small diameters steeply. Autumn is
lowest on both counts. A chart of mass or total number would get this backwards.

**3. The kitchen has the highest average hourly rate**, but it rests on the
weakest inputs in the whole project. *(Corrected 15 December 2026: this
previously read "the single largest per-hour exposure, at about twice the worst
outdoor hour", which is wrong in both halves. The cook's 2.81e7 particles/hour
is 0.94× the worst single outdoor hour — the construction worker's summer
morning rush, at 2.99e7. What is true is that her rate is the highest when each
scenario is averaged over the hours it actually works: 2.81e7 against the
construction worker's 2.09e7, a factor of 1.35. By annual total she ranks
fourth of five, because she is exposed for three hours a day rather than
eight or ten.)*

## What is measured and what is not

Each row of `olfactory_deposition_by_cell.csv` carries `pn_source`,
`ufp_fraction_source`, `fine_mode_source` and a summary `input_confidence` of
`measured`, `partly_measured` or `estimated`. Of the 20 ambient cells, 4 rest
on fully measured inputs, 15 are partly measured, and 1 is fully estimated.
Every indoor cell is `estimated`.

Carried in from Days 2–3, as corrected by the December 2026 verification pass:
of the 20 season × time-of-day concentrations, **7 are measured, 4 are upper
bounds and 9 are interpolations**, and 13 of 20 UFP fractions are
interpolations, because Gani's hourly curves are in a figure the thread could
not digitise. The four upper bounds are cells where Gani names a peak *hour*
but states no value for it, so the season's hourly maximum is assigned there;
one of them, winter morning rush, was previously mislabelled `measured`, when
in fact the paper puts the winter maximum at the 21:00 evening peak.

Added by this thread:

- **Mode GSDs.** Gani gives mode diameters but no widths. We use 1.7 for the
  ultrafine mode and 1.9 for the accumulation mode. Worth ±5 % on the answers.
- **Late-night ultrafine mode diameters.** Absent from Gani's text entirely. We
  scale each season's evening-rush ultrafine mode by that season's measured
  night/day median-diameter ratio.
- **The mode number split** is *solved*, not assumed: for each cell the model
  finds the split that reproduces that cell's UFP fraction from the Day 2–3
  file. So the split inherits the provenance of the UFP fraction rather than
  adding a new assumption.
- **Inhalation flow multiplier**, 2.0, above.
- **Work schedules** — how each scenario's exposure hours fall across the four
  time-of-day windows. Ours; the daily totals match the Day 2–3 hours.
- **Kitchen number concentration**, 1.0e5 cm⁻³. See below.

## Known weaknesses

**The kitchen number concentration is the weakest number in the model, and it
is probably low.** No one has measured a number size distribution or number
concentration in an Indian solid-fuel kitchen (Day 2–3 established this). We
anchored on Mönkkönen et al.'s 24,000–101,000 cm⁻³ for *cleaner-fuel* Indian
homes, which is a floor. The model's own mass cross-check says so: the assumed
size distribution at 1.0e5 cm⁻³ and ρ = 1.5 g/cm³ implies 186 µg/m³ PM2.5,
against the 609 µg/m³ Balakrishnan et al. measured. Reconciling the two needs
3.3e5 cm⁻³, which would make the cook's deposition 3.3× what the table above
shows and the largest exposure in the project by a wide margin. Both bounds are
in `sensitivity.csv`. We left the central value at the lower, better-sourced
figure and flagged the discrepancy rather than quietly picking the higher one.

**The kitchen distribution omits a sub-10 nm mode, and this is the largest
single uncertainty in the project.** Jathar et al. 2020 — one of the three
papers the kitchen distribution was built from — fit solid-fuel cookstove
emissions as *two* modes: GM 60 nm GSD 3 plus a sub-10 nm mode at GM 1 nm
GSD 2, the smaller one carrying 1× to 10× the larger one's particle number.
`data/indoor_cooking_scenario.json` recorded that fit correctly; the
`KITCHEN_MODES` construction then kept only the larger mode and dropped the
sub-10 nm one, and until the December 2026 verification pass nothing recorded
that it had. It matters enormously, because olfactory deposition peaks at
1–2 nm: substituting Jathar's own pair raises the cook's size-integrated
olfactory efficiency by **10× (sub-10 nm mode at 1× number) to 21× (at 10×)**,
more than every other uncertainty in the project combined, and in one direction
only. It stays out of the central case because Jathar measured *at the stove*,
and sub-10 nm particles coagulate and deposit within minutes while kitchen air
has minutes to hours to age — so some of that mode is certainly gone before it
is breathed, and nobody has measured how much. Both bounds are in
`sensitivity.csv` under the parameter `KITCHEN_MODES`. Read them as an upper
bound on the cook, not as an alternative central estimate.

**Flow rates are extrapolated beyond Garcia's fit.** Garcia fitted 15–30 L/min.
With the 2× multiplier, only the light-activity scenarios (24 L/min) sit inside
it; the construction worker is at 52 and the rickshaw puller at 100 L/min.
Every affected row is flagged `flow_outside_garcia_fit_range`. The correlation
is physically well-behaved there (deposition keeps falling with flow, as
diffusion theory requires) but it is an extrapolation and the two highest-effort
scenarios depend on it.

**Particle sizes are extrapolated above 100 nm**, also outside Garcia's range.
This matters little — olfactory deposition of 100 nm particles is already ~100×
below the peak and the extrapolation only pushes it lower — but the
`deposition_efficiency_curves.csv` rows are flagged.

**One nasal geometry, one monitoring site.** Garcia Model 1A is a single
37-year-old woman's nasal cavity; his own Models 1B and 1C vary the olfactory
area from 5.6 to 22 cm², a 4× spread that scales the per-cm² results directly.
And Gani's site is a university campus, not a traffic hotspot, so roadside
workers are very likely exposed to more than this model gives them.

**The third fitted mode is ignored in three cells.** Gani fits three modes in
autumn morning rush (35 / 120 / 234 nm), monsoon midday (27 / 90 / 177 nm) and
monsoon evening rush (27 / 76 / 203 nm). The model reads only the first two.
The dropped modes are all above 170 nm, where olfactory deposition efficiency
is below 0.006 %, so the effect is negligible — but it is an omission rather
than a decision, and it was undocumented before December 2026.

**A sensitivity sweep was silently inert.** The `SIZE_GRID_MIN_NM` sweep in
`write_sensitivity` reused a grid built outside the override, so all three
values returned a ratio of exactly 1.000 and the file reported, in effect, that
the grid's lower cut-off did not matter. Fixed 15 December 2026; it now rebuilds
the grid. The conclusion survives the fix — cutting the grid at 10 nm instead of
3 nm loses 2 % of ambient deposition and 9 % of the kitchen's, and extending it
to 1 nm changes nothing — but the old rows were evidence of nothing.

**Nothing here is a dose to the brain.** This is deposition on the olfactory
epithelium. What fraction of deposited particles translocates along the
olfactory nerve is a separate, much less certain step, and the model does not
attempt it.

## For Days 8–10

`olfactory_model.py` imports cleanly and every function is pure, so charts and
checks can call it directly rather than re-reading the CSVs. `run_model.py`
mutates `parameters` module attributes for its sweep — see `write_sensitivity`
for the pattern. `run_manifest.json` records the exact parameter set behind each
output, so a chart can state which assumptions produced it.
