"""
Run the olfactory deposition model over all five scenarios, five seasons and
four times of day, and write the result tables Days 8-10 will chart.

    python3 run_model.py

Reads the Day 2-3 files from ../data/ and writes to ./outputs/.
"""

import json
import os

import numpy as np
import pandas as pd

import olfactory_model as M
import parameters as P

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "outputs")

SEASONS = ["winter", "spring", "summer", "monsoon", "autumn"]
TIMES = ["morning_rush", "midday", "evening_rush", "late_night"]

# Night/day median mobility diameter ratio per season, from delhi_pn_by_season.csv.
# Used only to estimate the late-night ultrafine mode diameter, which Gani's
# text does not give.
NIGHT_DAY_MEDIAN_RATIO = {"winter": 80 / 65, "autumn": 80 / 65,
                          "spring": 65 / 40, "summer": 65 / 40,
                          "monsoon": 65 / 40}


def load_inputs():
    cells = pd.read_csv(os.path.join(DATA, "delhi_pn_by_season_timeofday.csv"))
    modes = pd.read_csv(os.path.join(DATA, "delhi_fitted_modes.csv"))
    scen = pd.read_csv(os.path.join(DATA, "scenario_breathing_assignments.csv"))
    with open(os.path.join(DATA, "indoor_cooking_scenario.json")) as fh:
        kitchen = json.load(fh)
    return cells, modes, scen, kitchen


def mode_diameters(modes, season, time_of_day):
    """Ultrafine and accumulation mode diameters for one cell, in nm, with a
    provenance string."""
    row = modes[(modes.season == season) & (modes.time_of_day == time_of_day)].iloc[0]
    coarse = float(row.mode2_dia_nm)
    if not np.isnan(row.mode1_dia_nm):
        return float(row.mode1_dia_nm), coarse, "measured"
    # Late night: Gani gives the accumulation mode only.
    ev = modes[(modes.season == season) & (modes.time_of_day == "evening_rush")].iloc[0]
    fine = float(ev.mode1_dia_nm) * NIGHT_DAY_MEDIAN_RATIO[season]
    return fine, coarse, "estimated_from_evening_rush"


def cell_distribution(diameters, cells, modes, season, time_of_day):
    c = cells[(cells.season == season) & (cells.time_of_day == time_of_day)].iloc[0]
    fine_nm, coarse_nm, mode_prov = mode_diameters(modes, season, time_of_day)
    f_fine, solved = M.solve_mode_split(diameters, fine_nm, coarse_nm,
                                        float(c.ufp_fraction))
    dist = M.build_distribution(diameters, [
        {"cmd_nm": fine_nm, "gsd": P.GSD_ULTRAFINE_MODE, "number_fraction": f_fine},
        {"cmd_nm": coarse_nm, "gsd": P.GSD_ACCUMULATION_MODE,
         "number_fraction": 1.0 - f_fine}])
    return {
        "pn_cm3": float(c.pn_cm3),
        "pn_source": c.pn_source,
        "ufp_fraction_target": float(c.ufp_fraction),
        "ufp_fraction_source": c.ufp_fraction_source,
        "ufp_fraction_achieved": M.ufp_fraction_of(diameters, dist),
        "ufp_split_solved": solved,
        "fine_mode_nm": fine_nm,
        "coarse_mode_nm": coarse_nm,
        "fine_mode_source": mode_prov,
        "fine_number_fraction": f_fine,
        "dist": dist,
    }


def kitchen_distribution(diameters):
    dist = M.build_distribution(diameters, P.KITCHEN_MODES)
    return {
        "pn_cm3": P.KITCHEN_PN_CM3,
        "pn_source": "estimated",
        "ufp_fraction_target": M.ufp_fraction_of(diameters, dist),
        "ufp_fraction_source": "estimated",
        "ufp_fraction_achieved": M.ufp_fraction_of(diameters, dist),
        "ufp_split_solved": True,
        "fine_mode_nm": P.KITCHEN_MODES[0]["cmd_nm"],
        "coarse_mode_nm": P.KITCHEN_MODES[1]["cmd_nm"],
        "fine_mode_source": "estimated",
        "fine_number_fraction": P.KITCHEN_MODES[0]["number_fraction"],
        "dist": dist,
    }


def input_confidence(pn_source, ufp_source, fine_mode_source, is_indoor):
    """One word for how much of this cell's input is measured."""
    if is_indoor:
        return "estimated"
    sources = [pn_source, ufp_source, fine_mode_source]
    n_meas = sum(1 for s in sources if s in ("measured", "derived"))
    if n_meas == 3:
        return "measured"
    if n_meas == 0:
        return "estimated"
    return "partly_measured"


def run():
    cells, modes, scen, kitchen = load_inputs()
    d = M.size_grid()
    os.makedirs(OUT, exist_ok=True)

    # Cache one distribution per ambient cell.
    ambient = {(s, t): cell_distribution(d, cells, modes, s, t)
               for s in SEASONS for t in TIMES}
    kitchen_dist = kitchen_distribution(d)

    rows, dist_rows = [], []
    for _, sc in scen.iterrows():
        name = sc.scenario
        vent_lpm = float(sc.ventilation_m3_per_min) * 1000.0
        is_indoor = (name == P.INDOOR_SCENARIO)
        schedule = P.WORK_SCHEDULE_HOURS[name]

        for season in SEASONS:
            for tod in TIMES:
                c = kitchen_dist if is_indoor else ambient[(season, tod)]
                res = M.deposited_per_hour(c["pn_cm3"], d, c["dist"], vent_lpm)
                hours = schedule[tod]
                rows.append({
                    "scenario": name,
                    "season": season,
                    "time_of_day": tod,
                    "environment": "indoor_kitchen" if is_indoor else "delhi_ambient",
                    "activity_level": sc.activity_level,
                    "ventilation_l_per_min": vent_lpm,
                    "inhalation_flow_l_per_min": res["inhalation_flow_lpm"],
                    "nasal_fraction": res["nasal_fraction"],
                    "pn_total_cm3": c["pn_cm3"],
                    "ufp_fraction": c["ufp_fraction_achieved"],
                    "fine_mode_nm": c["fine_mode_nm"],
                    "coarse_mode_nm": c["coarse_mode_nm"],
                    "olfactory_deposition_efficiency": res["olfactory_efficiency"],
                    "total_nasal_deposition_efficiency": res["total_nasal_efficiency"],
                    "inhaled_particles_per_hour": res["inhaled_particles_per_hour"],
                    "deposited_particles_per_hour": res["deposited_per_hour"],
                    "deposited_particles_per_hour_per_cm2":
                        res["deposited_per_hour_per_cm2"],
                    "exposure_hours_in_window": hours,
                    "deposited_particles_in_window":
                        res["deposited_per_hour"] * hours,
                    "pn_source": c["pn_source"],
                    "ufp_fraction_source": c["ufp_fraction_source"],
                    "fine_mode_source": c["fine_mode_source"],
                    "input_confidence": input_confidence(
                        c["pn_source"], c["ufp_fraction_source"],
                        c["fine_mode_source"], is_indoor),
                    "flow_outside_garcia_fit_range": res["flow_extrapolated"],
                })

    by_cell = pd.DataFrame(rows)
    by_cell.to_csv(os.path.join(OUT, "olfactory_deposition_by_cell.csv"),
                   index=False)

    # Daily totals per scenario x season, from the work schedule.
    daily = (by_cell.groupby(["scenario", "season", "environment",
                              "activity_level", "nasal_fraction"], as_index=False)
             .agg(exposure_hours_per_day=("exposure_hours_in_window", "sum"),
                  deposited_particles_per_day=("deposited_particles_in_window", "sum"),
                  inhaled_particles_per_day=("inhaled_particles_per_hour", "sum")))
    daily["deposited_particles_per_day_per_cm2"] = (
        daily.deposited_particles_per_day / P.OLFACTORY_AREA_CM2)
    daily["deposited_particles_per_year"] = daily.deposited_particles_per_day * 365.0
    # Confidence for the day = worst of the windows that actually contribute.
    worst = {"measured": 0, "partly_measured": 1, "estimated": 2}
    contrib = by_cell[by_cell.exposure_hours_in_window > 0]
    conf = (contrib.assign(rank=contrib.input_confidence.map(worst))
            .groupby(["scenario", "season"])["rank"].max().reset_index())
    conf["input_confidence"] = conf["rank"].map(
        {v: k for k, v in worst.items()})
    daily = daily.merge(conf[["scenario", "season", "input_confidence"]],
                        on=["scenario", "season"])
    daily = daily.drop(columns=["inhaled_particles_per_day"])
    daily.to_csv(os.path.join(OUT, "olfactory_deposition_daily.csv"), index=False)

    # Deposition efficiency curve vs diameter, at each scenario's flow.
    curve = []
    for _, sc in scen.iterrows():
        vent = float(sc.ventilation_m3_per_min) * 1000.0
        flow = M.inhalation_flow_lpm(vent)
        for dia in d:
            curve.append({
                "scenario": sc.scenario,
                "ventilation_l_per_min": vent,
                "inhalation_flow_l_per_min": flow,
                "diameter_nm": dia,
                "total_nasal_deposition": float(M.total_nasal_deposition(dia, flow)),
                "olfactory_fraction_of_deposited":
                    float(M.olfactory_fraction_of_deposited(dia, flow)),
                "olfactory_deposition_efficiency":
                    float(M.olfactory_deposition_efficiency(dia, flow)),
                "outside_garcia_size_range": not (
                    P.GARCIA_SIZE_RANGE_NM[0] <= dia <= P.GARCIA_SIZE_RANGE_NM[1]),
                "outside_garcia_flow_range": not (
                    P.GARCIA_FLOW_RANGE_LPM[0] <= flow <= P.GARCIA_FLOW_RANGE_LPM[1]),
            })
    pd.DataFrame(curve).to_csv(
        os.path.join(OUT, "deposition_efficiency_curves.csv"), index=False)

    # The size distributions the model actually used.
    for (season, tod), c in ambient.items():
        for dia, val in zip(d, c["dist"]):
            dist_rows.append({"environment": "delhi_ambient", "season": season,
                              "time_of_day": tod, "diameter_nm": dia,
                              "dn_dlnd_normalised": val,
                              "dn_dlnd_cm3": val * c["pn_cm3"]})
    for dia, val in zip(d, kitchen_dist["dist"]):
        dist_rows.append({"environment": "indoor_kitchen", "season": "all",
                          "time_of_day": "all", "diameter_nm": dia,
                          "dn_dlnd_normalised": val,
                          "dn_dlnd_cm3": val * kitchen_dist["pn_cm3"]})
    pd.DataFrame(dist_rows).to_csv(
        os.path.join(OUT, "size_distributions_used.csv"), index=False)

    write_sensitivity(d, cells, modes, scen)
    write_manifest(by_cell, kitchen_dist, d)
    return by_cell, daily


def write_sensitivity(d, cells, modes, scen):
    """One-at-a-time sweep of the estimated parameters, on a reference case:
    traffic police, winter, morning rush -- and on the rickshaw puller, whose
    answer depends most on the breathing-route assumption."""
    out = []

    def deposit(scenario_name, season, tod, **overrides):
        saved = {k: getattr(P, k) for k in overrides}
        for k, v in overrides.items():
            setattr(P, k, v)
        try:
            sc = scen[scen.scenario == scenario_name].iloc[0]
            vent = float(sc.ventilation_m3_per_min) * 1000.0
            # Rebuild the grid, so SIZE_GRID_* overrides take effect.
            dd = M.size_grid()
            if scenario_name == P.INDOOR_SCENARIO:
                c = kitchen_distribution(dd)
            else:
                c = cell_distribution(dd, cells, modes, season, tod)
            return M.deposited_per_hour(c["pn_cm3"], dd, c["dist"], vent)[
                "deposited_per_hour"]
        finally:
            for k, v in saved.items():
                setattr(P, k, v)

    cases = [
        ("traffic_police", "winter", "morning_rush"),
        ("cycle_rickshaw_puller", "winter", "morning_rush"),
        ("indoor_cook", "winter", "morning_rush"),
    ]
    sweeps = [
        ("GSD_ULTRAFINE_MODE", [1.6, 1.7, 1.8]),
        ("GSD_ACCUMULATION_MODE", [1.8, 1.9, 2.0]),
        ("INHALATION_FLOW_MULTIPLIER", [1.5, 2.0, 2.5]),
        ("BREATHER_TYPE", ["nose_breather", "normal_nasal_augmenter",
                           "mouth_breather"]),
        ("SIZE_GRID_MIN_NM", [1.0, 3.0, 10.0]),
    ]
    for scenario_name, season, tod in cases:
        base = deposit(scenario_name, season, tod)
        for param, values in sweeps:
            for v in values:
                got = deposit(scenario_name, season, tod, **{param: v})
                out.append({
                    "case": f"{scenario_name}|{season}|{tod}",
                    "parameter": param,
                    "value": v,
                    "deposited_particles_per_hour": got,
                    "ratio_to_baseline": got / base,
                })
        # Kitchen number concentration, indoor case only.
        if scenario_name == P.INDOOR_SCENARIO:
            for v in [P.KITCHEN_PN_RANGE_CM3[0], P.KITCHEN_PN_CM3,
                      P.KITCHEN_PN_RANGE_CM3[1], kitchen_pn_from_mass(d)]:
                got = deposit(scenario_name, season, tod, KITCHEN_PN_CM3=v)
                out.append({
                    "case": f"{scenario_name}|{season}|{tod}",
                    "parameter": "KITCHEN_PN_CM3",
                    "value": v,
                    "deposited_particles_per_hour": got,
                    "ratio_to_baseline": got / base,
                })
            # The sub-10 nm mode this project's kitchen distribution omits.
            # Jathar et al. 2020 fit one at GM 1 nm GSD 2 carrying 1x-10x the
            # larger mode's number. Run as an UPPER BOUND, not an alternative
            # central case: Jathar measured at the stove, and sub-10 nm
            # particles partly coagulate away before the air is breathed.
            # The grid must reach below 1 nm for this to be integrated at all.
            for label, kmodes in P.KITCHEN_MODES_JATHAR_WITH_NUCLEATION.items():
                got = deposit(scenario_name, season, tod,
                              KITCHEN_MODES=kmodes,
                              SIZE_GRID_MIN_NM=0.8,
                              SIZE_GRID_POINTS=1200)
                out.append({
                    "case": f"{scenario_name}|{season}|{tod}",
                    "parameter": "KITCHEN_MODES",
                    "value": f"jathar_2020_with_sub10nm_mode_at_{label}_number",
                    "deposited_particles_per_hour": got,
                    "ratio_to_baseline": got / base,
                })
    pd.DataFrame(out).to_csv(os.path.join(OUT, "sensitivity.csv"), index=False)


def kitchen_pn_from_mass(d):
    """The kitchen number concentration that would reproduce the measured
    609 ug/m3 PM2.5 under the assumed size distribution and density. A
    cross-check, not an input."""
    dist = M.build_distribution(d, P.KITCHEN_MODES)
    per_particle = M.mass_concentration_ug_m3(1.0, d, dist)
    return P.KITCHEN_PM25_UG_M3 / per_particle


def write_manifest(by_cell, kitchen_dist, d):
    manifest = {
        "model": "Nose-to-brain olfactory deposition, Days 4-7",
        "deposition_correlation": "Garcia, Schroeter & Kimbell 2015, Inhal. Toxicol. 27(8):394-403, Eqs 1-3, Model 1A",
        "breathing_route": "ICRP Publication 66 nasal fractions via HPA-RPD-023 Table 11",
        "particle_data": "Gani et al. 2020, Atmos. Chem. Phys. 20:8533-8549 (Day 2-3 files)",
        "ventilation": "US EPA Exposure Factors Handbook 2011 Table 6-2 (Day 2-3 files)",
        "parameters": {k: v for k, v in vars(P).items()
                       if k.isupper() and not k.startswith("_")},
        "provenance_notes": {k: v for k, v in vars(P).items()
                             if k.startswith("PROVENANCE_")},
        "diffusivity_calibration_factor": M.DIFFUSIVITY_CALIBRATION,
        "kitchen_pn_implied_by_609_ug_m3": kitchen_pn_from_mass(d),
        "cells": int(len(by_cell)),
    }
    with open(os.path.join(OUT, "run_manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=2, default=str)


if __name__ == "__main__":
    by_cell, daily = run()
    pd.set_option("display.width", 200)
    print(f"Wrote {len(by_cell)} cell rows and {len(daily)} daily rows to outputs/\n")

    print("Deposited particles per hour, by scenario and season "
          "(averaged over times of day):")
    piv = by_cell.pivot_table(index="scenario", columns="season",
                              values="deposited_particles_per_hour")
    print(piv[SEASONS].map(lambda x: f"{x:.3g}"))

    print("\nDeposited particles per working day, winter:")
    w = daily[daily.season == "winter"].sort_values(
        "deposited_particles_per_day", ascending=False)
    for _, r in w.iterrows():
        print(f"  {r.scenario:24s} {r.deposited_particles_per_day:.3g} "
              f"({r.exposure_hours_per_day:.0f} h, nasal fraction "
              f"{r.nasal_fraction:.2f}, inputs {r.input_confidence})")
