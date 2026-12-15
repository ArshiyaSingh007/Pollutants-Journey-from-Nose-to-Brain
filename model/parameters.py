"""
Every adjustable assumption in the olfactory deposition model, in one place.

Each parameter carries a PROVENANCE entry saying whether it is MEASURED (read
from a source), DERIVED (arithmetic on measured values) or ESTIMATED (our
construction). Days 8-10 should vary the ESTIMATED ones.

Nothing in this file is computed. parameters.py has no imports from the rest of
the model so it can be edited freely.
"""

# ---------------------------------------------------------------------------
# 1. Nasal vs oral breathing  --  the Day 2-3 carried-over gap
# ---------------------------------------------------------------------------
# Olfactory deposition happens only on air that goes through the nose.
#
# ICRP Publication 66 Table 11, percentage of total ventilatory airflow passing
# through the nose. We could not reach ICRP 66 itself; these are read from its
# reproduction as Table 11 of HPA-RPD-023 (Bailey MR & Puncher M, 2007,
# "Uncertainty Analysis of the ICRP Human Respiratory Tract Model applied to
# Interpretation of Bioassay Data for Depleted Uranium", Health Protection
# Agency, Radiation Protection Division, Chilton), which names ICRP 66 Table 11
# as its source. VERIFIED 2026-12-15 against that report's own text:
#
#   Activity level   normal nasal augmenter   mouth breather   nose breather
#   sleep                      100%                 70%             100%
#   sitting                    100%                 70%             100%
#   light exercise             100%                 40%             100%
#   heavy exercise              50%                 30%             100%
#
# ICRP's activity levels map to adult male ventilation (m3/h): sleep 0.45,
# sitting 0.54, light exercise 1.5, heavy exercise 3.0 -- i.e. 7.5, 9, 25 and
# 50 L/min. Verified against HPA-RPD-023 Table 8, which attributes them to
# ICRP 66 Table B.15. These are minute ventilation, and so are the anchors
# below; the x2 inhalation-flow multiplier is applied only where Garcia's
# correlation needs an inspiratory flow.
#
# HPA-RPD-023 also reports that of the 30 healthy young adults in Niinimaa et
# al. (1980, 1981), about 20 were "normal augmenters" who switched to oro-nasal
# breathing at a ventilation rate of about 2.1 m3/h -- 35 L/min, the switch
# point the brief flagged. The L/min conversion is ours; the report gives only
# m3/h. Two thirds of that sample being normal augmenters is why this is the
# model's default breather type.
#
# We model the normal nasal augmenter as a piecewise curve: fully nasal up to
# the 35 L/min switch point, then falling linearly to the ICRP heavy-exercise
# value of 0.50 at 50 L/min, and flat above. This hits both ICRP anchors
# (25 L/min -> 1.00, 50 L/min -> 0.50) and the measured switch point.
#
# This is the single adjustable parameter the brief asked for: change
# BREATHER_TYPE, or edit the anchor points below.
BREATHER_TYPE = "normal_nasal_augmenter"   # or "nose_breather" or "mouth_breather"

NASAL_FRACTION_ANCHORS = {
    # ventilation (L/min) -> fraction of inhaled air passing through the nose
    "normal_nasal_augmenter": [(0.0, 1.00), (35.0, 1.00), (50.0, 0.50), (200.0, 0.50)],
    "nose_breather":          [(0.0, 1.00), (200.0, 1.00)],
    "mouth_breather":         [(0.0, 0.70), (9.0, 0.70), (25.0, 0.40), (50.0, 0.30),
                               (200.0, 0.30)],
}
PROVENANCE_nasal_fraction = (
    "MEASURED anchors (ICRP 66 via HPA-RPD-023 Table 11; Niinimaa switch point), "
    "ESTIMATED interpolation shape between them"
)

# ---------------------------------------------------------------------------
# 2. Breathing flow rate seen by the nose
# ---------------------------------------------------------------------------
# Garcia et al. 2015 ran steady inhalation at 15, 22.5 and 30 L/min, calling
# 15 L/min the resting flow. Resting MINUTE ventilation is about 7.5 L/min, so
# their Q is roughly twice the minute ventilation: inhalation occupies about
# half the breath cycle, so mean inspiratory flow is about 2x minute volume.
#
# Our scenario ventilation rates are minute ventilation, so we multiply.
INHALATION_FLOW_MULTIPLIER = 2.0
PROVENANCE_inhalation_flow_multiplier = "ESTIMATED (duty-cycle argument; Garcia's own resting flow is consistent with it)"

# Garcia's correlation was fitted over 15-30 L/min. Above that we extrapolate.
GARCIA_FLOW_RANGE_LPM = (15.0, 30.0)

# ---------------------------------------------------------------------------
# 3. Garcia et al. 2015 deposition correlations
# ---------------------------------------------------------------------------
# Garcia GJM, Schroeter JD, Kimbell JS (2015). "Olfactory deposition of inhaled
# nanoparticles in humans." Inhalation Toxicology 27(8):394-403.
#
#   Eq 1  total nasal deposition efficiency
#           eta  = 1 - exp(-A * Dp^B / Q^C)
#   Eq 2  olfactory fraction of deposited particles
#           F0   = a * exp(-b * Dp^c / Q^d)
#   Eq 3  eta_olfactory = F0 * eta
#
# VERIFIED 2026-12-15 against the full text at pmc.ncbi.nlm.nih.gov/articles/
# PMC4745908. The forms above, the coefficients and the standard errors below
# are as published. An earlier note in this project described them as
# "reconstructed because the exponent signs did not survive text extraction";
# the reconstruction was correct and the equations are now read, not inferred.
#
# Dp = particle diffusion coefficient in cm2/s, Q = inhalation flow in L/min.
# Coefficients as published, with the paper's own uncertainties.
GARCIA_ETA = {"A": 28.3, "B": 0.659, "C": 0.502}
GARCIA_ETA_SD = {"A": 0.7, "B": 0.002, "C": 0.007}
GARCIA_F0 = {"a": 0.046, "b": 19.0, "c": 0.42, "d": 0.60}
GARCIA_F0_SD = {"a": 0.001, "b": 11.0, "c": 0.05, "d": 0.16}
PROVENANCE_garcia = "MEASURED (published fitted coefficients, Model 1A, verified against three reported deposition values)"

# Model 1A geometry, for dose per unit area.
OLFACTORY_AREA_CM2 = 11.2          # Model 1A; Garcia also ran 5.6 (1B) and 22.0 (1C)
NASAL_AREA_CM2 = 201.6
PROVENANCE_olfactory_area = "MEASURED (Garcia 2015 Model 1A, a 37-year-old woman's CT scan)"

# Garcia covers 1-100 nm. Above 100 nm the correlation is extrapolated; it is
# diffusion-only, so it understates nothing that matters for the olfactory
# region (impaction does not deliver particles there) but it is still outside
# the fitted range.
GARCIA_SIZE_RANGE_NM = (1.0, 100.0)

# ---------------------------------------------------------------------------
# 4. Size distribution shape
# ---------------------------------------------------------------------------
# Gani et al. 2020 give fitted mode DIAMETERS but no GSDs (Day 2-3 gap).
GSD_ULTRAFINE_MODE = 1.7           # NOTES.md suggests 1.6-1.8
GSD_ACCUMULATION_MODE = 1.9        # NOTES.md suggests 1.8-2.0
PROVENANCE_gsd = "ESTIMATED (no GSD in Gani 2020; range suggested in Day 2-3 NOTES.md)"

# Late-night ultrafine mode diameters are missing from Gani's text entirely.
# We scale each season's evening-rush ultrafine mode by that season's
# night/day median-diameter ratio (winter & autumn 80/65, warm seasons 65/40),
# because night aerosol is aged and coarser.
LATE_NIGHT_UF_MODE_FROM_EVENING = True
PROVENANCE_late_night_mode = "ESTIMATED (scaled from evening rush by the measured night/day median diameter ratio)"

# Integration grid over particle diameter.
SIZE_GRID_MIN_NM = 3.0
SIZE_GRID_MAX_NM = 560.0           # upper end of the Gani SMPS range
SIZE_GRID_POINTS = 400

# ---------------------------------------------------------------------------
# 5. Indoor solid-fuel kitchen
# ---------------------------------------------------------------------------
# Size distribution is the Day 2-3 construction from indoor_cooking_scenario.json.
# The kitchen NUMBER concentration was never measured for a solid-fuel chulha.
#
# CORRECTED 2026-12-15. This project previously cited Monkkonen et al. 2005 as
# "24,000-101,000 cm-3 during cooking". That conflated two different numbers:
# 24,000 cm-3 is the Mysore LPG mean OUTSIDE cooking periods, and 101,000 cm-3
# is the Nagpur one-hour maximum, from a different city and a different
# averaging method. The paper's actual DURING-COOKING one-hour means are
# 53,100 cm-3 (Mysore LPG) and 72,800 cm-3 (Mysore kerosene), with one-minute
# peaks above 300,000 cm-3. All of these are cleaner fuels than a chulha, so
# they are a floor for solid fuel.
#
# The lower bound was therefore raised from 2.4e4 (a non-cooking baseline, not
# a credible floor for a solid-fuel kitchen in use) to 5.3e4, the lowest
# measured during-cooking one-hour mean. The central 1.0e5 cm-3 is unchanged:
# it still sits just above the cleaner-fuel during-cooking range, as a floor
# for solid fuel should.
KITCHEN_PN_CM3 = 1.0e5
KITCHEN_PN_RANGE_CM3 = (5.3e4, 3.0e5)
PROVENANCE_kitchen_pn = "ESTIMATED (no solid-fuel kitchen number concentration exists; anchored on the Monkkonen 2005 cleaner-fuel DURING-COOKING range, 53,100-72,800 cm-3, as a floor)"

KITCHEN_MODES = [
    {"cmd_nm": 30.0, "gsd": 1.8, "number_fraction": 0.6},
    {"cmd_nm": 100.0, "gsd": 2.0, "number_fraction": 0.4},
]
PROVENANCE_kitchen_modes = "ESTIMATED (Day 2-3 construction reconciling Tiwari 2014, Shen 2017, Jathar 2020)"

# KNOWN ONE-SIDED OMISSION, quantified 2026-12-15.
# Jathar et al. 2020 fit solid-fuel cookstove emissions as TWO modes: GM 60 nm
# GSD 3 plus a sub-10 nm mode at GM 1 nm GSD 2, the latter carrying 1x to 10x
# the former's particle number. KITCHEN_MODES above keeps only the larger mode
# (re-cast as 30/100 nm for aged indoor air) and drops the sub-10 nm mode
# entirely. That omission was never recorded until this verification pass.
#
# It matters more than anything else in the model: olfactory deposition peaks
# at 1-2 nm, so substituting Jathar's own pair raises the size-integrated
# olfactory efficiency by 10x (sub-10 nm mode at 1x number) to 21x (at 10x).
#
# It is left out of the central case because Jathar measured AT THE STOVE.
# Sub-10 nm particles coagulate and deposit within minutes and kitchen air has
# minutes to hours to age, so some of that mode is certainly gone before it is
# breathed -- but how much is unknown, because nobody has measured it. Treat
# these as an upper bound on the cook, not as an alternative central case.
KITCHEN_MODES_JATHAR_WITH_NUCLEATION = {
    "1x": [{"cmd_nm": 60.0, "gsd": 3.0, "number_fraction": 0.5},
           {"cmd_nm": 1.0, "gsd": 2.0, "number_fraction": 0.5}],
    "10x": [{"cmd_nm": 60.0, "gsd": 3.0, "number_fraction": 1.0 / 11.0},
            {"cmd_nm": 1.0, "gsd": 2.0, "number_fraction": 10.0 / 11.0}],
}
PROVENANCE_kitchen_modes_jathar = "MEASURED mode parameters (Jathar 2020), ESTIMATED that they survive to breathing height unchanged -- they do not; this is an upper bound"

# For the 609 ug/m3 mass cross-check only.
PARTICLE_DENSITY_G_CM3 = 1.5
KITCHEN_PM25_UG_M3 = 609.0

# ---------------------------------------------------------------------------
# 6. Work schedules: how each scenario's exposure hours fall across the day
# ---------------------------------------------------------------------------
# Hours spent in each time-of-day window. Totals match the hours_exposed_per_day
# in scenario_breathing_assignments.csv. The split itself is ours.
WORK_SCHEDULE_HOURS = {
    "traffic_police":        {"morning_rush": 3.0, "midday": 3.0, "evening_rush": 2.0, "late_night": 0.0},
    "street_vendor":         {"morning_rush": 2.0, "midday": 5.0, "evening_rush": 3.0, "late_night": 0.0},
    "construction_worker":   {"morning_rush": 3.0, "midday": 5.0, "evening_rush": 0.0, "late_night": 0.0},
    "cycle_rickshaw_puller": {"morning_rush": 2.0, "midday": 1.0, "evening_rush": 3.0, "late_night": 0.0},
    "indoor_cook":           {"morning_rush": 1.5, "midday": 0.0, "evening_rush": 1.5, "late_night": 0.0},
}
PROVENANCE_work_schedule = "ESTIMATED (ours; totals match the Day 2-3 hours_exposed_per_day)"

# The indoor cook breathes kitchen air, not Delhi ambient, and the kitchen
# distribution carries no season or time-of-day dependence. Her results are
# therefore flat across those axes by construction, not by measurement.
INDOOR_SCENARIO = "indoor_cook"

# ---------------------------------------------------------------------------
# 7. Physical constants
# ---------------------------------------------------------------------------
BOLTZMANN_J_PER_K = 1.380649e-23
TEMPERATURE_K = 310.15             # 37 C, airway temperature
AIR_VISCOSITY_PA_S = 1.89e-5       # air at 37 C
AIR_MEAN_FREE_PATH_NM = 70.5       # at 37 C, 1 atm
