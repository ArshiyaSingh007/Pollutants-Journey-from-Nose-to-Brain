"""
Core physics of the nose-to-brain deposition model.

Everything here is a pure function of its arguments plus parameters.py. No file
reading, no scenario logic -- that lives in run_model.py, so Days 8-10 can
import these functions directly and sweep them.

Chain of reasoning implemented here, for one season x time-of-day cell and one
worker:

    particle number concentration  (Gani 2020)
      x size distribution shape    (Gani fitted modes + assumed GSD)
      x olfactory deposition efficiency per size  (Garcia 2015 Eqs 1-3)
      x fraction of air breathed through the nose (ICRP 66)
      x minute ventilation                        (EPA / ICRP)
      = particles deposited on the olfactory region per hour
"""

import numpy as np

import parameters as P


# ---------------------------------------------------------------------------
# Particle diffusion coefficient
# ---------------------------------------------------------------------------

# Garcia et al. 2015, Table 1: particle diameter (nm) -> diffusivity (cm2/s).
GARCIA_TABLE1 = np.array([
    [1.00, 5.32e-2],
    [1.67, 1.91e-2],
    [2.78, 6.91e-3],
    [4.64, 2.49e-3],
    [7.74, 9.04e-4],
    [12.92, 3.29e-4],
    [21.54, 1.21e-4],
    [35.94, 4.52e-5],
    [59.95, 1.73e-5],
    [100.00, 6.94e-6],
])


def cunningham_slip(diameter_nm):
    """Cunningham slip correction factor."""
    kn = 2.0 * P.AIR_MEAN_FREE_PATH_NM / np.asarray(diameter_nm, dtype=float)
    return 1.0 + kn * (1.257 + 0.4 * np.exp(-1.1 / kn))


def _stokes_einstein_cm2_s(diameter_nm):
    """Stokes-Einstein diffusivity in cm2/s, uncalibrated."""
    d_m = np.asarray(diameter_nm, dtype=float) * 1e-9
    d_m2_s = (P.BOLTZMANN_J_PER_K * P.TEMPERATURE_K * cunningham_slip(diameter_nm)
              / (3.0 * np.pi * P.AIR_VISCOSITY_PA_S * d_m))
    return d_m2_s * 1e4


# Our Stokes-Einstein evaluation runs a few per cent above Garcia's Table 1,
# because the paper does not state the air viscosity and temperature it used.
# We calibrate by the mean ratio over their ten tabulated sizes, so that the
# deposition correlations are fed the same diffusivities they were fitted on.
DIFFUSIVITY_CALIBRATION = float(np.mean(
    GARCIA_TABLE1[:, 1] / _stokes_einstein_cm2_s(GARCIA_TABLE1[:, 0])
))


def diffusivity_cm2_s(diameter_nm):
    """Particle diffusion coefficient in cm2/s, on Garcia's scale."""
    return _stokes_einstein_cm2_s(diameter_nm) * DIFFUSIVITY_CALIBRATION


# ---------------------------------------------------------------------------
# Garcia et al. 2015 deposition correlations
# ---------------------------------------------------------------------------

def total_nasal_deposition(diameter_nm, flow_lpm):
    """Garcia Eq 1: fraction of inhaled particles depositing in the nose."""
    dp = diffusivity_cm2_s(diameter_nm)
    g = P.GARCIA_ETA
    return 1.0 - np.exp(-g["A"] * dp ** g["B"] * flow_lpm ** (-g["C"]))


def olfactory_fraction_of_deposited(diameter_nm, flow_lpm):
    """Garcia Eq 2: of the particles deposited in the nose, the share landing
    on the olfactory region."""
    dp = diffusivity_cm2_s(diameter_nm)
    g = P.GARCIA_F0
    return g["a"] * np.exp(-g["b"] * dp ** g["c"] * flow_lpm ** (-g["d"]))


def olfactory_deposition_efficiency(diameter_nm, flow_lpm):
    """Garcia Eq 3: fraction of INHALED particles depositing on the olfactory
    region, as a function of particle diameter (nm) and steady inhalation flow
    rate (L/min)."""
    return (total_nasal_deposition(diameter_nm, flow_lpm)
            * olfactory_fraction_of_deposited(diameter_nm, flow_lpm))


# ---------------------------------------------------------------------------
# Breathing route
# ---------------------------------------------------------------------------

def nasal_fraction(ventilation_lpm, breather_type=None):
    """Fraction of inhaled air that passes through the nose, from the ICRP 66
    anchors in parameters.py. Only this air can deposit on the olfactory
    region."""
    bt = breather_type or P.BREATHER_TYPE
    anchors = np.array(P.NASAL_FRACTION_ANCHORS[bt], dtype=float)
    return float(np.interp(ventilation_lpm, anchors[:, 0], anchors[:, 1]))


def inhalation_flow_lpm(ventilation_lpm):
    """Convert minute ventilation to the steady inspiratory flow rate that
    Garcia's correlations take."""
    return ventilation_lpm * P.INHALATION_FLOW_MULTIPLIER


# ---------------------------------------------------------------------------
# Size distributions
# ---------------------------------------------------------------------------

def size_grid():
    """Log-spaced diameter grid in nm."""
    return np.logspace(np.log10(P.SIZE_GRID_MIN_NM),
                       np.log10(P.SIZE_GRID_MAX_NM),
                       P.SIZE_GRID_POINTS)


def lognormal_number_fraction(diameters_nm, cmd_nm, gsd):
    """dN/dlnD for a unit-number lognormal mode, evaluated on the grid."""
    ln_sigma = np.log(gsd)
    return (1.0 / (np.sqrt(2.0 * np.pi) * ln_sigma)
            * np.exp(-((np.log(diameters_nm) - np.log(cmd_nm)) ** 2)
                     / (2.0 * ln_sigma ** 2)))


def build_distribution(diameters_nm, modes):
    """Number concentration density dN/dlnD, normalised to one particle total.

    modes: list of {"cmd_nm", "gsd", "number_fraction"}.
    """
    dndlnd = np.zeros_like(diameters_nm, dtype=float)
    for m in modes:
        dndlnd += m["number_fraction"] * lognormal_number_fraction(
            diameters_nm, m["cmd_nm"], m["gsd"])
    # Renormalise over the finite grid so the integral is exactly 1.
    ln_d = np.log(diameters_nm)
    total = np.trapezoid(dndlnd, ln_d)
    return dndlnd / total


def ufp_fraction_of(diameters_nm, dndlnd, cutoff_nm=100.0):
    """Share of the number distribution below the UFP cutoff."""
    ln_d = np.log(diameters_nm)
    mask = diameters_nm <= cutoff_nm
    return float(np.trapezoid(dndlnd[mask], ln_d[mask])
                 / np.trapezoid(dndlnd, ln_d))


def solve_mode_split(diameters_nm, cmd_fine_nm, cmd_coarse_nm,
                     target_ufp_fraction, gsd_fine=None, gsd_coarse=None):
    """Find the number fraction in the ultrafine mode that reproduces a cell's
    UFP (<100 nm) share of total number.

    This is how the model uses Gani's measured UFP fractions rather than
    inventing a mode split: the mode diameters come from the fitted-modes file,
    the split is solved so the resulting distribution has the measured UFP
    share.
    """
    gsd_fine = gsd_fine or P.GSD_ULTRAFINE_MODE
    gsd_coarse = gsd_coarse or P.GSD_ACCUMULATION_MODE

    def ufp_at(f_fine):
        modes = [{"cmd_nm": cmd_fine_nm, "gsd": gsd_fine, "number_fraction": f_fine},
                 {"cmd_nm": cmd_coarse_nm, "gsd": gsd_coarse,
                  "number_fraction": 1.0 - f_fine}]
        return ufp_fraction_of(diameters_nm, build_distribution(diameters_nm, modes))

    lo, hi = 0.0, 1.0
    if target_ufp_fraction <= ufp_at(lo):
        return 0.0, False          # target unreachable: all-coarse already too UFP-rich
    if target_ufp_fraction >= ufp_at(hi):
        return 1.0, False          # target unreachable: even all-fine is not enough
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if ufp_at(mid) < target_ufp_fraction:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi), True


# ---------------------------------------------------------------------------
# The deposition calculation
# ---------------------------------------------------------------------------

def deposited_per_hour(total_number_cm3, diameters_nm, dndlnd_normalised,
                       ventilation_lpm, breather_type=None):
    """Particles deposited on the olfactory region per hour of exposure.

    total_number_cm3        total particle number concentration
    dndlnd_normalised       size distribution shape, integrating to 1
    ventilation_lpm         minute ventilation

    Returns a dict with the deposited number per hour, the size-integrated
    deposition efficiency, and the intermediate terms, so Days 8-10 can see
    where a number came from.
    """
    ln_d = np.log(diameters_nm)
    flow = inhalation_flow_lpm(ventilation_lpm)
    eta_olf = olfactory_deposition_efficiency(diameters_nm, flow)

    # Number-weighted olfactory deposition efficiency across the distribution.
    eff = float(np.trapezoid(dndlnd_normalised * eta_olf, ln_d))
    eff_nasal_total = float(np.trapezoid(
        dndlnd_normalised * total_nasal_deposition(diameters_nm, flow), ln_d))

    f_nasal = nasal_fraction(ventilation_lpm, breather_type)

    # Volume of air inhaled through the NOSE per hour, in cm3.
    air_cm3_per_hour = ventilation_lpm * 60.0 * 1000.0 * f_nasal

    deposited = total_number_cm3 * air_cm3_per_hour * eff

    return {
        "deposited_per_hour": deposited,
        "deposited_per_hour_per_cm2": deposited / P.OLFACTORY_AREA_CM2,
        "olfactory_efficiency": eff,
        "total_nasal_efficiency": eff_nasal_total,
        "nasal_fraction": f_nasal,
        "inhalation_flow_lpm": flow,
        "air_inhaled_nasally_m3_per_hour": air_cm3_per_hour / 1e6,
        "inhaled_particles_per_hour": total_number_cm3 * air_cm3_per_hour,
        "flow_extrapolated": not (P.GARCIA_FLOW_RANGE_LPM[0] <= flow
                                  <= P.GARCIA_FLOW_RANGE_LPM[1]),
    }


def mass_concentration_ug_m3(total_number_cm3, diameters_nm, dndlnd_normalised,
                             density_g_cm3=None, cutoff_nm=2500.0):
    """Mass concentration implied by a number distribution, for cross-checks."""
    rho = density_g_cm3 or P.PARTICLE_DENSITY_G_CM3
    ln_d = np.log(diameters_nm)
    mask = diameters_nm <= cutoff_nm
    d_cm = diameters_nm * 1e-7
    mass_per_particle_g = rho * (np.pi / 6.0) * d_cm ** 3
    mass_g_cm3 = total_number_cm3 * np.trapezoid(
        (dndlnd_normalised * mass_per_particle_g)[mask], ln_d[mask])
    return mass_g_cm3 * 1e6 * 1e6      # g/cm3 -> ug/m3
