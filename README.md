# Pollutants' Journey from Nose to Brain

**How many of Delhi's ultrafine particles land on the one patch of tissue that
connects inhaled air directly to the brain — estimated for four outdoor workers
and one indoor cook, across five seasons and four times of day.**

This is a small, fully reproducible exposure model. `python3 model/run_model.py`
regenerates every table in this repository; `python3 model/checks.py` verifies
the implementation against six values the source papers state in their own text.
No number here is hand-entered into prose: every figure is drawn from a
committed CSV by `analysis/figures.py`.

**Read the comparisons, not the counts.** The absolute magnitudes in this
repository are good to perhaps a factor of 3. The orderings between people are
considerably firmer, because every scenario runs through the same deposition
correlation, the same nasal geometry and the same breathing model, so the most
uncertain factors divide out of a ratio. Where a number rests on something we
constructed rather than read, it is marked — in the CSVs by a `*_source` column,
in the charts by hatching or a dashed line, and in the prose by saying so.

---

## Contents

- [The problem](#the-problem)
- [Why look at this at all](#why-look-at-this-at-all)
- [Where the approach came from](#where-the-approach-came-from)
- [The approach](#the-approach)
- [Results](#results)
- [How much of this is measured](#how-much-of-this-is-measured)
- [What would change the answers](#what-would-change-the-answers)
- [Reproducing it](#reproducing-it)
- [Repository layout](#repository-layout)
- [Sources](#sources)
- [Licence](#licence)

---

## The problem

The brain is unusually well defended. The blood–brain barrier — a sheath of
tightly joined endothelial cells wrapping the brain's capillaries — exists
precisely to keep circulating material out, and it is good at its job. Most of
what you inhale that reaches the bloodstream never reaches neural tissue.

There is one exception, and it is anatomical rather than chemical. At the roof
of the nasal cavity sits the **olfactory epithelium**: roughly 11 cm² of tissue,
about 5.6 % of the nose's internal surface, through which the olfactory
receptor neurons pass. Those neurons are not protected by the blood–brain
barrier. They are bare nerve endings sitting in the airstream on one side, and
they synapse in the olfactory bulb — inside the skull — on the other. A particle
that deposits on that patch is one nerve away from the brain, and has bypassed
the barrier entirely rather than crossed it.

This is not hypothetical, though neither is it settled. Oberdörster et al.
(2004) exposed rats to 36 nm ¹³C ultrafine particles for six hours and found a
persistent rise in olfactory-bulb ¹³C — 0.35 µg/g on day 1, still 0.43 µg/g on
day 7 — and concluded that deposition on the olfactory mucosa followed by
translocation along the olfactory nerve was the most likely route, while noting
they had not directly imaged particles inside the nerve axons. Maher et al.
(2016) then recovered magnetite nanoparticles from the frontal cortex of 37
human brains, mostly **rounded or spherical, 10–150 nm**; the angular
cubo-octahedral crystals the body forms itself were comparatively rare. They
attribute the rounded particles to high-temperature combustion and friction
sources and propose direct entry via the olfactory bulb. That evidence is
correlative, and the translocation step remains the weakest link in the chain —
but the anatomy that would permit it is not in doubt.

So the question this repository asks is the first quantitative one in that
chain:

> For a person who spends their working life in Delhi's air, how many ultrafine
> particles land on the olfactory epithelium — and does it differ between
> people in ways that matter?

**The boundary of the question matters as much as the question.** This is
deposition **on** the olfactory epithelium. It is *not* a dose **to** the brain.
What fraction of deposited particles then travels along the olfactory nerve is a
separate step, far less certain, and this model does not attempt it. Every
result below should be read as "particles arriving at the door", not "particles
through it".

## Why look at this at all

Three things make the question worth the arithmetic.

**Air pollution is now implicated in neurological disease, and nobody can say
how.** Epidemiology has linked long-term particulate exposure to dementia,
cognitive decline and Parkinson's disease. The association keeps appearing; the
mechanism does not. The olfactory route is the most direct physical candidate,
and it is one of the few that can actually be quantified from existing
measurements rather than assumed.

**Delhi is the hard case, and its particle *number* is not the number anyone
reports.** Air quality in Delhi is discussed almost entirely in PM2.5 mass. But
mass is dominated by the largest particles in the distribution, and olfactory
deposition is driven by the smallest — these are nearly opposite weightings of
the same aerosol. A city can be getting worse on mass and better on
nose-to-brain exposure, or the reverse, and nothing in a public AQI figure would
show it. [Finding 2](#finding-2-delhis-dirtiest-season-is-not-its-worst-season)
below is exactly this: Delhi's worst season by mass is not its worst season by
this route.

**Exposure is not evenly distributed, and the usual intuition about who gets the
most is wrong.** A traffic policeman standing in an intersection, a vendor
beside it, a construction worker, a rickshaw puller pedalling through it and a
woman cooking over a solid-fuel chulha are exposed to very different air for
very different hours at very different breathing rates. Which of them has the
highest nose-to-brain exposure is not obvious, and
[Finding 1](#finding-1-working-harder-does-not-buy-more-deposition) shows the
obvious answer is wrong.

## Where the approach came from

The method is an assembly, not an invention. Each link in the chain already
existed and had been measured by someone; what was missing was the multiplication.

The load-bearing piece is **Garcia, Schroeter and Kimbell (2015)**, who ran
computational fluid dynamics on a CT-derived human nasal cavity, tracked 1–100 nm
particles at three inhalation flow rates, and — crucially — published fitted
correlations for both total nasal deposition and the **olfactory share of what
deposits**. That second quantity is the rare one. Plenty of work gives nasal
deposition; almost nothing gives how much of it lands specifically on the
olfactory region. Their Equations 1–3 are what make this calculation possible at
all, and everything else in the model exists to feed them.

The other three links:

- **What is in the air** comes from the Delhi Aerosol Supersite study
  (**Gani et al. 2020**), which ran a scanning mobility particle sizer for
  fifteen months and reports particle *number* and size distribution by season
  and hour — not mass. Number-and-size is exactly what the deposition
  correlation needs and exactly what routine monitoring does not provide.
- **How much air each person moves** comes from the **US EPA Exposure Factors
  Handbook**, cross-checked against **ICRP Publication 66** reference ventilation
  rates, which agree closely.
- **How much of that air goes through the nose** comes from **ICRP Publication
  66 Table 11**. This turned out to matter more than anything else about the
  people: above roughly 35 L/min most people stop breathing purely through the
  nose, and air routed through the mouth cannot deposit on the olfactory region
  at all.

## The approach

For one person in one season × time-of-day cell:

```
  particle number concentration        Gani et al. 2020
× size distribution shape              Gani fitted modes + assumed GSD
× olfactory deposition efficiency      Garcia et al. 2015, Eqs 1–3
× fraction of air breathed nasally     ICRP Publication 66
× minute ventilation                   US EPA Exposure Factors Handbook
= particles deposited on the olfactory region per hour
```

Five scenarios — traffic policeman, street vendor, construction worker,
cycle-rickshaw puller, indoor cook — across five seasons and four times of day,
each weighted by the hours that person actually spends in that window. 100 cells
in all.

Two design choices are worth stating, because they are where most of the honesty
lives:

**The mode split is solved, not assumed.** Gani publishes fitted mode
*diameters* but not the number split between them. Rather than invent one, the
model finds, for each cell, the split that reproduces that cell's measured
ultrafine fraction. The split therefore inherits the provenance of the measured
fraction instead of adding a new assumption on top of it.

**Everything adjustable lives in one file with a provenance tag.**
`model/parameters.py` holds every assumption, each labelled `MEASURED`, `DERIVED`
or `ESTIMATED`. `model/outputs/sensitivity.csv` sweeps the estimated ones;
`model/outputs/run_manifest.json` records the exact parameter set behind each
output.

### The curve everything rests on

Olfactory deposition is driven by Brownian diffusion. A particle lands on the
olfactory epithelium only if it happens to wander there while passing the roof
of the nasal cavity. Smaller particles diffuse faster, and slower air gives them
longer to do it — so **particle diameter and flow rate are the only two
variables that really matter**, and all three findings below fall out of this
one curve.

![Olfactory deposition efficiency against particle diameter, at three inhalation flow rates. Efficiency peaks near 1% for 1 nm particles and falls about a hundredfold by 100 nm. The band marking Delhi's fitted ultrafine modes, 19 to 39 nm, sits on the steep part of the curve.](analysis/figures/1_deposition_curve.png)

Note how small the efficiencies are: at 3 nm and light breathing about 0.59 % of
inhaled particles reach the olfactory region, and by 300 nm that is 0.003 %. The
large absolute counts further down come almost entirely from how many particles
are in Delhi's air — 35,000 to 52,500 per cubic centimetre — inhaled at 12 to 50
litres a minute for eight hours.

---

## Results

### Finding 1: working harder does not buy more deposition

The cycle-rickshaw puller moves **4.2 times** as much air as the traffic
policeman and ends up with about **5 % more** deposition on his olfactory region
for it.

![A four-bar bridge from the traffic policeman to the rickshaw puller. Breathing 4.2 times the air multiplies deposition by 4.17; half that air going through the mouth multiplies it by 0.50; faster air depositing less efficiently multiplies it by another 0.50. The net is 1.20 to 1.26 times ten to the seventh particles per hour.](analysis/figures/2_effort_bridge.png)

Two effects cancel the extra air, and both are consequences of the same exertion
that supplies it. At 50 L/min of minute ventilation he sits on ICRP 66's
heavy-exercise row, where a normal nasal augmenter sends only half of each breath
through the nose. The remaining half arrives faster, and because deposition is
diffusion-driven, faster air gives each particle less time to reach the wall:
his size-integrated efficiency is 0.011 % against the policeman's 0.022 %.

The practical reading is that **the olfactory route does not reward exertion**,
so an intervention aimed at the hardest-working outdoor occupations would not be
targeting the highest nose-to-brain dose. It would still be targeting the highest
*lung* dose, which is a different and much larger quantity — the puller inhales
4.2× the particles, and nearly everything the nose does not catch goes to the
lungs.

> **This finding rests on one number.** It is the 50 % heavy-exercise nasal
> fraction, and it reverses if the puller happens to be an obligate
> nose-breather: his deposition then doubles, to 1.51×10⁸ particles on a winter
> working day against the construction worker's 1.22×10⁸, and he becomes the most
> exposed outdoor worker. HPA-RPD-023 reports that about 20 of the 30 adults in
> Niinimaa et al.'s sample were normal augmenters, so this is a statement about
> the majority pattern, not about every individual.
> See `analysis/outputs/nose_breather_effect.csv`.

### Finding 2: Delhi's dirtiest season is not its worst season

Spring and summer deposit about **59 % more** particles per hour worked than
winter does, although winter has the highest measured particle number of the five
seasons at 52,500 cm⁻³.

![Two panels. Left, mean particle number concentration by season: winter highest at 52,500 per cubic centimetre, then spring, summer, autumn, monsoon. Right, olfactory deposition per hour worked: summer and spring highest, then monsoon, winter, autumn. The orderings are different.](analysis/figures/3_season_order.png)

What separates the seasons is particle *size*, not particle count. Winter and
autumn air has a daytime median mobility diameter of about 65 nm and fitted
ultrafine modes of 26–39 nm; in spring, summer and monsoon the median falls to
about 40 nm and the ultrafine modes to 19–30 nm. Warm-season aerosol is younger
and smaller, and the deposition curve rewards small diameters steeply.

Within each band the ordering *does* follow concentration — winter beats autumn,
spring and summer beat monsoon — so the two effects are separable and both are
real. All four outdoor scenarios show the same seasonal shape, because it is a
property of the aerosol rather than of the person breathing it.

**The consequence for anyone reading air-quality data is direct: a chart of PM
mass, or even of total particle number, gets this backwards.** Delhi's winter is
its most visibly and most dangerously polluted season by mass. It is not its
worst season for this particular route into the brain.

### Finding 3: the kitchen is the highest hourly rate and the shakiest number

The woman cooking on a solid-fuel chulha has the **highest average hourly
exposure** in the study — 2.81×10⁷ particles an hour, against 2.09×10⁷ for the
construction worker and 1.32×10⁷ for the traffic policeman, each averaged over
the hours they actually work. She also has by far the widest uncertainty.

![Annual olfactory deposition by scenario with uncertainty bands, on a log scale. The four outdoor workers span 2.9 to 6.1 times ten to the tenth particles per year with bands about 5.5 times wide. The indoor cook's central estimate is 3.1 times ten to the tenth but her band spans 31-fold.](analysis/figures/4_annual_band.png)

Two things pull in opposite directions for her. She breathes the dirtiest air,
but for three hours a day rather than eight or ten, so her central **annual**
total ranks fourth of five. Change the kitchen concentration to the value implied
by the measured 609 µg/m³ PM2.5 — 3.3×10⁵ cm⁻³ rather than the 1.0×10⁵ used here
— and she moves to first, above the construction worker, with nothing else
touched.

Among the four outdoor workers the central estimates span only a factor of 2.1,
from 2.9×10¹⁰ to 6.1×10¹⁰ particles a year. **That narrowness is itself a
result**: hours worked and exertion move the annual total much less than one
would expect, because the per-hour rate varies so little between them.

> **The single largest uncertainty in this project is not in the band above.**
> Jathar et al. 2020 — one of the three papers the kitchen size distribution was
> built from — fit solid-fuel cookstove emissions as *two* modes: GM 60 nm plus a
> **sub-10 nm mode at GM 1 nm**, the small one carrying 1× to 10× the large one's
> particle number. This model's kitchen distribution keeps only the larger mode.
> Because olfactory deposition peaks at 1–2 nm, substituting Jathar's own pair
> raises the cook's deposition **10× to 21×** — more than every other uncertainty
> here combined, and in one direction only. It is kept out of the central case
> because Jathar measured *at the stove*, and sub-10 nm particles coagulate away
> within minutes while kitchen air has minutes to hours to age. How much survives
> to breathing height is simply unknown. Both bounds are in
> `model/outputs/sensitivity.csv` under `KITCHEN_MODES`, deliberately excluded
> from the band so they cannot be mistaken for a symmetric uncertainty.

### The numbers themselves

Per **working day**, winter, central estimates:

| Scenario | Hours/day | Particles/day | Inputs |
|---|---:|---:|---|
| Construction worker | 8 | 1.22×10⁸ | partly measured |
| Street vendor | 10 | 1.08×10⁸ | partly measured |
| Traffic policeman | 8 | 8.88×10⁷ | partly measured |
| Indoor cook | 3 | 8.44×10⁷ | **estimated** |
| Cycle-rickshaw puller | 6 | 7.54×10⁷ | partly measured |

Annualised, every outdoor scenario lands between 2.9×10¹⁰ and 6.1×10¹⁰ particles
per year on roughly 11 cm² of epithelium. Treat those magnitudes as good to about
a factor of 3; treat the orderings above as considerably firmer.

---

## How much of this is measured

![A grid of the twenty ambient season-by-time-of-day cells, showing the provenance of the particle number concentration and the ultrafine fraction in each. Measured cells are solid; constructed ones are hatched. Seven concentrations are measured, four are upper bounds and nine are interpolations.](analysis/figures/5_provenance.png)

Of the 20 ambient cells, **4 rest on fully measured inputs, 15 are partly
measured and 1 is fully estimated**. Every indoor cell is estimated. Each row of
`model/outputs/olfactory_deposition_by_cell.csv` carries `pn_source`,
`ufp_fraction_source`, `fine_mode_source` and a summary `input_confidence`, so
nothing has to be taken on trust.

Gani et al. publish their hourly curves as a figure, and this project never
digitised it — only the minima, maxima and peak hours stated in the running text
could be read. **Digitising that one figure would convert thirteen of these cells
to measured values and is the single highest-value improvement available.**

Three things are extrapolated beyond their source's fitted range, and each is
flagged in the output files:

- **Flow.** Garcia fitted 15–30 L/min. Only the light-activity scenarios
  (24 L/min inspiratory flow) sit inside it; the construction worker is at 52 and
  the rickshaw puller at 100. The correlation stays physically well-behaved
  there — deposition keeps falling with flow, as diffusion theory requires — but
  these are extensions, not results. Flagged `flow_outside_garcia_fit_range`.
- **Particle size above 100 nm.** Matters little: olfactory deposition at 100 nm
  is already ~100× below the peak, and the extrapolation only pushes it lower.
- **Nasal geometry.** Garcia Model 1A is one 37-year-old woman's CT scan. His
  own Models 1B and 1C span 5.6 to 22 cm² of olfactory area, a 4× spread applied
  here as a ×0.50–×2.00 band.

And one error is **one-sided and uncovered by any band**: Gani's monitoring site
is on a university campus about 150 m from an arterial road, which the authors
themselves describe as not a traffic hotspot. The traffic policeman and the
rickshaw puller are therefore modelled on air that is almost certainly cleaner
than what they breathe.

### Verification

Every citation, assumption and number in this repository was re-checked against
its primary source on 15 December 2026. Six claims were wrong or overstated and
have been corrected; one substantive omission was found and quantified; one
sensitivity sweep turned out to have been silently inert. The central results did
not move. **[`VERIFICATION.md`](VERIFICATION.md) records what was checked, what
was wrong, what was fixed and what remains unresolved.**

## What would change the answers

In descending order of what it would buy:

1. **Measure the sub-10 nm end of real kitchen air.** Worth ×10–×21 on the cook.
   Now the largest open question in the project.
2. **Digitise Gani et al. Figure 3.** Converts 13 of 20 concentration cells from
   interpolations and upper bounds to measured values. Needs a figure, not new
   science.
3. **Find or measure a number size distribution in an Indian solid-fuel
   kitchen.** None exists. Everything about the cook rests on a constructed
   distribution and a concentration borrowed from cleaner-fuel homes.
4. **Obtain ICRP Publication 66 itself.** Finding 1 turns on one number, read
   from a reproduction that names its source (HPA-RPD-023 Table 11) but is still
   secondary.
5. **Get roadside rather than campus concentrations** for the traffic-exposed
   scenarios.

## Reproducing it

Python 3.10 or newer.

```bash
git clone <this repository>
cd <this repository>
pip install -r requirements.txt

cd model
python3 checks.py        # verifies the implementation against the source papers
python3 run_model.py     # regenerates model/outputs/

cd ../analysis
python3 uncertainty.py   # regenerates analysis/outputs/
python3 figures.py       # regenerates analysis/figures/
```

`checks.py` exits non-zero if any check fails, so it works as a CI step.
`run_model.py` is deterministic and writes no timestamps: on an unchanged
repository every output file reproduces byte for byte, which is the cheapest way
to confirm that a change you made did only what you meant it to.

To vary an assumption, edit `model/parameters.py` — nothing is computed in that
file and it imports nothing from the rest of the model — then re-run `checks.py`
and `run_model.py`.

## Repository layout

```
data/        Inputs and their provenance. NOTES.md says where every number
             came from and which ones we constructed. Nothing here is a model
             output.
model/       The model. parameters.py holds every assumption;
             olfactory_model.py the physics as pure functions; run_model.py
             the scenarios; checks.py the self-tests. README.md documents the
             calculation and its known weaknesses.
analysis/    Uncertainty runs and the figures. uncertainty.py imports the
             model directly and changes nothing in it; figures.py draws every
             chart in this README from the committed CSVs.
```

| File | What it holds |
|---|---|
| `model/outputs/olfactory_deposition_by_cell.csv` | **Main result.** One row per scenario × season × time of day, with provenance flags |
| `model/outputs/olfactory_deposition_daily.csv` | Per working day and per year |
| `model/outputs/sensitivity.csv` | One-at-a-time sweep of every estimated parameter |
| `model/outputs/run_manifest.json` | The exact parameter set behind each output |
| `model/outputs/deposition_efficiency_curves.csv` | Efficiency vs diameter at each scenario's flow |
| `model/outputs/size_distributions_used.csv` | The distribution used in each cell |
| `analysis/outputs/annual_uncertainty_band.csv` | Central, low and high annual totals |
| `analysis/outputs/nose_breather_effect.csv` | Baseline vs pure nose-breather |
| `analysis/outputs/geometry_band_by_cell.csv` | Garcia Models 1B / 1A / 1C |
| `analysis/outputs/breathing_route_*.csv` | All three ICRP breather types |

## Sources

**Deposition physics.** Garcia GJM, Schroeter JD, Kimbell JS (2015).
"Olfactory deposition of inhaled nanoparticles in humans." *Inhalation
Toxicology* 27(8):394–403. DOI 10.3109/08958378.2015.1066904.
[Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC4745908)

**Delhi particle data.** Gani S, Bhandari S, Patel K, Seraj S, Soni P, Arub Z,
Habib G, Hildebrandt Ruiz L, Apte JS (2020). "Particle number concentrations and
size distribution in a polluted megacity: the Delhi Aerosol Supersite study."
*Atmospheric Chemistry and Physics* 20:8533–8549. DOI 10.5194/acp-20-8533-2020.
[Full text](https://acp.copernicus.org/articles/20/8533/2020/)

**Breathing route.** ICRP Publication 66, Table 11, read from its reproduction as
Table 11 of Bailey MR & Puncher M (2007), *Uncertainty Analysis of the ICRP Human
Respiratory Tract Model applied to Interpretation of Bioassay Data for Depleted
Uranium*, HPA-RPD-023, Health Protection Agency.
[PDF](https://assets.publishing.service.gov.uk/media/5a7e0faded915d74e33efcd6/HpaRpd023.pdf)

**Ventilation rates.** US EPA, *Exposure Factors Handbook: 2011 Edition*,
Chapter 6, Tables 6-1 and 6-2.
[PDF](https://www.epa.gov/sites/production/files/2015-09/documents/efh-chapter06.pdf) ·
ICRP 66 Table B.15 reference rates via HPA-RPD-023 Table 8.

**Motivating evidence** (background for the problem statement; not inputs to the
model). Oberdörster G, Sharp Z, Atudorei V, Elder A, Gelein R, Kreyling W, Cox C
(2004). "Translocation of inhaled ultrafine particles to the brain."
*Inhalation Toxicology* 16:437–445. DOI 10.1080/08958370490439597 ·
Maher BA, Ahmed IAM, Karloukovski V, MacLaren DA, Foulds PG, Allsop D, Mann DMA,
Torres-Jardón R, Calderón-Garcidueñas L (2016). "Magnetite pollution
nanoparticles in the human brain." *PNAS* 113(39):10797–10801.
DOI 10.1073/pnas.1605941113.

**Kitchen scenario.** Balakrishnan K et al. (2013), *Environmental Health* 12:77
(609 µg/m³ measured 24-h kitchen PM2.5) · Mönkkönen P et al. (2005), *Sci. Total
Environ.* 347:131–147 (number concentrations in Indian urban kitchens) · Tiwari M
et al. (2014), *Atmos. Pollut. Res.* 5:145–150 · Shen G et al. (2017), *ES&T*
51:6522–6532 · Jathar SH et al. (2020), *Aerosol Sci. Technol.* 54(10):1231–1243.

Per-claim verification status for all of these is in
[`VERIFICATION.md`](VERIFICATION.md); per-number provenance is in
[`data/NOTES.md`](data/NOTES.md).

## Licence

Code and documentation in this repository are released under the
[MIT Licence](LICENSE).

The underlying measurements are **not** ours and are not covered by it. Gani et
al. 2020 is published open-access under CC BY 4.0. The EPA handbook and
HPA-RPD-023 are government publications. Garcia et al. 2015, Balakrishnan et al.
2013 and the four kitchen papers carry their publishers' own terms. The data
files here record derived values and provenance so the work can be checked and
rerun; **cite the original papers, not this repository, for any measurement you
take from it.**
