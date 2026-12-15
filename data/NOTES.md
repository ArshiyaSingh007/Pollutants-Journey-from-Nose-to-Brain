# Days 2-3: data collection notes

Collected 2026-12-15 for the nose-to-brain deposition model. Nothing here is a model
output — these are the input numbers and where each one comes from.

## Files

| File | What it holds |
|---|---|
| `delhi_pn_by_season.csv` | Seasonal mean and hourly extremes of total particle number, UFP fraction, median diameter |
| `delhi_pn_by_season_timeofday.csv` | Number concentration and UFP fraction for each season x time-of-day cell the model needs |
| `delhi_fitted_modes.csv` | Lognormal mode diameters by season and time of day |
| `delhi_mode_contributions.csv` | Nucleation / Aitken / accumulation shares and concentration ranges |
| `breathing_rates.csv` | Minute ventilation by activity level, EPA and ICRP |
| `scenario_breathing_assignments.csv` | Which ventilation rate each of the five scenarios gets |
| `indoor_cooking_scenario.json` | The 609 ug/m3 kitchen case and its size-distribution evidence |

Every row carries a `measured_or_estimated` column (or a `status` field in the JSON).
`measured` means read from the source. `estimated` means we constructed it.

## 1. Delhi particle data

Source: Gani, S., Bhandari, S., Patel, K., Seraj, S., Soni, P., Arub, Z., Habib, G.,
Hildebrandt Ruiz, L., Apte, J. S. (2020). "Particle number concentrations and size
distribution in a polluted megacity: the Delhi Aerosol Supersite study."
*Atmospheric Chemistry and Physics* 20, 8533-8549.
https://acp.copernicus.org/articles/20/8533/2020/

- SMPS, 12-560 nm mobility diameter, one scan per 135 s, Jan 2017 to Apr 2018,
  one site (IIT Delhi campus).
- Seasons in the paper are winter, spring, summer, monsoon, autumn. It does **not**
  use "post-monsoon" — autumn is the nearest equivalent.
- Mode definitions: nucleation 12-25 nm, Aitken 25-100 nm, accumulation 100-560 nm.
- UFP here means < 100 nm.

### What is measured vs estimated

Measured and taken straight from the paper:
- Seasonal mean total number: winter 52,500, spring 49,000, summer 43,400,
  monsoon 35,400, autumn 38,000 cm-3.
- The hourly minimum and maximum for each season, and the hours at which the peaks
  and troughs occur. Re-read from the paper on 15 December 2026 and corrected:
  **winter** low 14:00, peaks 08:00 and 21:00, with the 77,500 cm-3 maximum stated
  to be at the 21:00 evening peak; **spring** low near 15:00, peaks 08:00 and 21:00;
  **summer** low near 03:00, peaks 08:00, 11:00 and 21:00; **monsoon** low 04:00,
  maximum at midday 12:00 with a secondary 21:00 peak; **autumn** low 13:00, peaks
  07:00 and 21:00. For spring, summer and autumn the paper names the peak hours but
  does not say which of them holds the season's stated maximum.
- UFP fraction of number: ~65% winter and autumn, 75% spring, 78% summer, 80%
  monsoon; ~85% in warm-season daytime; ~55% at night in winter and autumn.
- Hourly UFP extremes: 17,200 cm-3 (autumn midday) to 52,500 cm-3 (winter evening).
- Median diameter: 50 nm (16:00) to 90 nm (03:00) in winter and autumn; 35 nm
  (12:00) to 75 nm (03:00) in the three warm seasons.
- All the fitted mode diameters in `delhi_fitted_modes.csv` for morning rush,
  midday and evening rush.

Estimated by us, flagged in the files:
- **Thirteen of the twenty season x time-of-day number concentrations**, in two
  kinds. The paper's hourly curves are in Figure 3, and we could only read the
  stated minima, maxima and their hours from the text.
  - *Nine interpolations*: the paper names no hourly value for that window, so we
    interpolated within the season's range. `pn_source` is `estimated`.
  - *Four upper bounds*: the paper names a peak **hour** for that window but states
    no value for it, so we assign the season's hourly maximum there. `pn_source` is
    `estimated_upper_bound`. These are winter, spring and autumn morning rush and
    summer midday.
  - *Seven measured*: an hourly value is stated for that window.

  **Corrected 15 December 2026.** This previously read "eleven interpolated, nine
  measured". Two of the nine were not measured. Winter morning rush was labelled
  `measured` at 77,500 cm-3, but the paper puts the winter maximum at the 21:00
  evening peak and gives no value for the 08:00 morning peak. Summer midday was
  labelled `measured` at 54,200 cm-3 on the basis of an 11:00 peak, but the paper
  names 08:00, 11:00 and 21:00 as summer peak hours without saying which holds the
  maximum. Both are now upper bounds. Keeping the season maximum in the morning
  rush biases winter and spring **high**, which runs against this project's own
  finding that the warm seasons deposit more, so the bias is conservative with
  respect to that conclusion. Digitising Figure 3 would replace all thirteen with
  measured values and is still the single highest-value fix available.
- **Thirteen of the twenty UFP fractions.** `delhi_pn_by_season_timeofday.csv` flags
  the PN and the UFP fraction separately (`pn_source`, `ufp_fraction_source`),
  because a cell can have a measured concentration and an assumed UFP share. Five
  fractions are measured, two are derived from the paper's stated hourly UFP extremes
  (winter evening 52,500 / 77,500 and autumn midday 17,200 / 25,500).
- Late-night UFP fractions in spring and summer, taken as 0.50 from the paper's
  "under half" statement. Monsoon late night was raised to 0.67, because 0.50 would
  put absolute UFP at 12,900 cm-3, below the paper's own stated hourly minimum of
  17,200 cm-3. Winter and autumn nights use the measured 0.55.

  **Method mismatch, found 15 December 2026.** The "under half" statement is from
  Section 3.6 and reads: "For all seasons the late night ultrafine mode
  concentrations contributed to less than half of the total PN concentration."
  That is the share of the **fitted ultrafine lognormal mode**, not the fraction of
  particles below 100 nm, which is what this column holds and what Section 3.2
  reports elsewhere as a percentage. The fitted ultrafine mode does not capture
  every sub-100 nm particle, so 0.50 is likely an **underestimate** of the <100 nm
  fraction — which is independent support for the monsoon adjustment to 0.67, and
  means the spring and summer late-night cells probably understate deposition.
- Which of a season's named peak hours holds its stated maximum, for spring, summer
  and autumn. We assign it to the morning rush (midday for summer). See the upper-bound
  note above.

### Independently verified, 15 December 2026
Every number attributed to Gani et al. above was re-read against the paper's full
text at https://acp.copernicus.org/articles/20/8533/2020/. The five seasonal means,
all five hourly ranges, the UFP fractions by season and time of day, the 17,200 and
52,500 cm-3 hourly UFP extremes, the median diameters, the mode definitions and
**all fifteen fitted mode diameters in `delhi_fitted_modes.csv`** reproduce exactly.
Two attributions were wrong and are corrected above. One detail is added: the site is
about 150 m from an arterial road, which Gani et al. still describe as not a traffic
hotspot.

### Consistency checks run on these files
Every season x time-of-day concentration sits inside that season's measured hourly
range, and every cell's absolute UFP concentration (PN x fraction) sits inside the
paper's measured hourly UFP range of 17,200 to 52,500 cm-3. All m3/min to m3/h
conversions in `breathing_rates.csv` agree, and every scenario in
`scenario_breathing_assignments.csv` matches its EPA row. All seven files parse.

### Gaps
- **Table 1 and Table 3 cell values.** Both tables are served as images, so we have
  only the values the running text restates. The late-night ultrafine mode diameters
  are missing entirely (the text gives only the accumulation mode, ~100 nm in summer
  and monsoon, ~120 nm in spring, autumn and winter). Mode *number fractions* per
  season x time-of-day cell are also missing; `delhi_mode_contributions.csv` has only
  the ranges the text gives.
- No GSD values for the fitted modes. The model will need an assumed GSD, probably
  1.6-1.8 for the ultrafine mode and 1.8-2.0 for the accumulation mode.
- One site only, on the top floor of a four-storey building on the IIT Delhi campus,
  about 150 m from an arterial road. Roadside exposure for traffic-exposed workers is
  likely higher; Gani et al. themselves note the site is not a traffic hotspot.
- Three cells have a **third** fitted mode (autumn morning 234 nm, monsoon midday
  177 nm, monsoon evening 203 nm) which the model does not read. All are above
  170 nm, where olfactory deposition efficiency is under 0.006 %, so the effect is
  negligible, but it is an omission rather than a decision.

## 2. Breathing rates

Sources:
- US EPA, *Exposure Factors Handbook: 2011 Edition*, Chapter 6 (Inhalation Rates),
  Table 6-2 (short-term, m3/min, by activity level) and Table 6-1 (long-term daily).
  https://www.epa.gov/sites/production/files/2015-09/documents/efh-chapter06.pdf
- ICRP reference ventilation rates. **Re-sourced 15 December 2026.** These were
  previously taken from a table in *Radioprotection* (2019) that reproduces them.
  They are now read from Table 8 of Bailey MR & Puncher M (2007), *Uncertainty
  Analysis of the ICRP Human Respiratory Tract Model applied to Interpretation of
  Bioassay Data for Depleted Uranium*, HPA-RPD-023, Health Protection Agency,
  Radiation Protection Division, Chilton — which attributes them to ICRP
  Publication 66 Table B.15, so the primary table is now named. Values confirmed
  unchanged: adult male 0.45 (sleep), 0.54 (rest/sitting), 1.5 (light exercise),
  3.0 (heavy exercise) m3/h; adult female 0.32, 0.39, 1.25, 2.7.
  https://assets.publishing.service.gov.uk/media/5a7e0faded915d74e33efcd6/HpaRpd023.pdf

The single German BfS row that used to sit in `breathing_rates.csv` has been removed:
no scenario used it and no retrievable citation was ever recorded for it.

**Verified 15 December 2026.** Every EPA Table 6-2 value in `breathing_rates.csv`
reproduces exactly against the handbook PDF. One label was wrong: the long-term row
read "adults 31 to <51", but EPA lists 31-<41 and 41-<51 as separate rows (both
16.0 m3/day); it is now split in two.

EPA and ICRP agree closely: EPA moderate (0.026-0.029 m3/min = 1.56-1.74 m3/h) sits
on ICRP light exercise (1.5), and EPA high (0.050 m3/min = 3.0 m3/h) equals ICRP heavy
exercise exactly. Either set can be used; the files carry both.

### Gaps and flags
- **The four outdoor scenarios were not named in the brief we received**, so
  `scenario_breathing_assignments.csv` uses traffic police, street vendor,
  construction worker and cycle-rickshaw puller as placeholders. Confirm or replace
  these, and the hours per day, before Day 4.
- Every activity-level assignment in that file is ours, not from a source. The
  ventilation value attached to each level is from EPA.
- EPA values are for a US population. Indian adults are on average smaller, so these
  are likely slight overestimates; we found no India-specific handbook equivalent.
- **Nasal versus oral breathing fraction is not yet collected.** *(Closed in the
  model stage: ICRP 66 Table 11, read from its reproduction as Table 11 of the same
  HPA-RPD-023 report. See `model/README.md`.)* This matters a great
  deal for a nose-to-brain model: olfactory deposition only happens on the nasal
  route, and people switch to oro-nasal breathing above roughly 35 L/min, which the
  cycle-rickshaw scenario exceeds. ICRP 66 has these fractions by activity level but
  we could not reach the report text. This is the main outstanding item for Day 4.

## 3. Indoor solid-fuel kitchen

The 609 ug/m3 PM2.5 figure carries over from Day 1. **Full citation added and
verified 15 December 2026:** Balakrishnan K, Ghosh S, Ganguli B, Sambandam S, Bruce N,
Barnes DF, Smith KR (2013). "State and national household concentrations of PM2.5 from
solid cookfuel use: Results from measurements and modeling in India for estimation of
the global burden of disease." *Environmental Health* 12:77.
https://pmc.ncbi.nlm.nih.gov/articles/PMC3851863

609 ug/m3 is the **measured** mean 24-hour kitchen-area PM2.5 in solid-cookfuel
households across the four monitored states (95% CI 547-671, median 472). The same
paper's **modelled** national average is lower, 450 ug/m3 (95% CI 318-640). Using the
modelled figure instead of the measured one would cut the implied number concentration
by about a quarter.

**We did not find a number size distribution measured in an Indian solid-fuel kitchen.**
This was already flagged as a gap at the end of Day 1 and it remains one. What exists is:

- Tiwari M, Sahu SK, Bhangare RC, Yousaf A, Pandit GG (2014), "Particle size
  distributions of ultrafine combustion aerosols generated from household fuels",
  *Atmos. Pollut. Res.* 5:145-150, DOI 10.5094/APR.2014.018 — the closest match: SMPS
  measurements of Indian household fuels including firewood, dung cake and coal,
  geometric mean diameters between 48 and 152 nm, dung cake highest, biomass number
  concentrations of order 1e7 cm-3. The per-fuel table is behind ScienceDirect's block
  on automated fetching, so we have the range but not the individual fuel values.
  **Worth retrieving by hand — it is the single best source for this scenario.**
  *(Verified 15 Dec 2026 against the abstract. One earlier claim withdrawn: we stated
  "laboratory burns, not a kitchen". The abstract does not say which, and we cannot
  reach the methods. The title implies controlled generation, but it is not confirmed.)*
- Shen G, Gaddam CK, Ebersviller SM, Vander Wal RL, Williams C, Faircloth JW, Jetter JJ,
  Hays MD (2017), "A laboratory comparison of emission factors, number size distributions
  and morphology of ultrafine particles from 11 different household cookstove-fuel
  systems", *ES&T* 51:6522-6532, PMID 28485591 — three distribution shapes: unimodal
  peaking 30-40 nm, unimodal peaking below 30 nm, and bimodal. *(Verified 15 Dec 2026.
  One earlier claim softened: we stated "solid fuels 73-88% of particles below 30 nm".
  The abstract gives only 13-88% across all eleven systems. The per-fuel figures in
  `indoor_cooking_scenario.json` are consistent with it — LPG 13 and solid fuel 88 sit
  exactly at its two ends, which is good circumstantial support — but they could not be
  re-verified, and are now flagged as unverified in that file.)*
- Jathar SH, Sharma N, Bilsback KR, Pierce JR, Vanhanen J, Gordon TD, Volckens J (2020),
  "Emissions and radiative impacts of sub-10 nm particles from biofuel and fossil fuel
  cookstoves", *Aerosol Sci. Technol.* 54(10):1231-1243, DOI 10.1080/02786826.2020.1769837
  — fitted median solid-fuel distribution: large mode GM 60 nm GSD 3 **and a sub-10 nm
  mode at GM 1 nm GSD 2, carrying 1x to 10x the larger mode's particle number**.
  *(Verified 15 Dec 2026. The second mode is the most consequential thing in this file:
  the model's kitchen distribution drops it, and doing so understates the cook's
  olfactory deposition by a factor of 10 to 21. See `model/README.md`. Caution: the
  paper gives the large mode's GSD as 3 in Sect 2.2 and as 2 in Sect 3.3.)*
- Monkkonen P, Pai P, Maynard A, Lehtinen KEJ, Hameri K, Rechkemmer P, Ramachandran G,
  Prasad B, Kulmala M (2005), "Fine particle number and mass concentration measurements
  in urban Indian households", *Sci. Total Environ.* 347:131-147 — urban Indian homes in
  Nagpur and Mysore, CPC 3007 (>10 nm), no size bins. *(Verified 15 Dec 2026 against the
  full text, and **corrected**: we stated "number concentrations during cooking of
  24,000-101,000 cm-3 (1-hour)". That conflates two numbers. 24,000 cm-3 is the Mysore
  LPG mean* outside *cooking periods; 101,000 cm-3 is the Nagpur one-hour maximum, a
  different city and a different averaging. The actual during-cooking one-hour means are
  53,100 cm-3 for LPG and 72,800 cm-3 for kerosene, with one-minute peaks above
  300,000 cm-3. The model's kitchen lower bound has been raised from 2.4e4 to 5.3e4
  because of this.)*

The bimodal distribution in `indoor_cooking_scenario.json` (30 nm / 100 nm, GSD 1.8
and 2.0, 60/40 number split) is **our construction** reconciling these: a fresh
combustion mode near 30 nm and an aged, coagulated indoor mode near 100 nm, the
latter justified by Tiwari's higher GM diameters for dung cake and by the fact that
kitchen aerosol has minutes to hours to coagulate rather than seconds. Treat it as an
assumption to vary in sensitivity analysis, not as data.

A second caution: 609 ug/m3 is a *mass* concentration and everything else in this
scenario is *number*. Converting between them needs an assumed particle density and
the full size distribution, and the result is very sensitive to both. The honest
approach is to model the kitchen in number terms from the size distribution above and
use 609 ug/m3 only as a cross-check.
