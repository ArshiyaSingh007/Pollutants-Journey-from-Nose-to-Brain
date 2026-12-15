"""
Days 8-10: uncertainty and alternative-assumption runs.

Three things the Day 4-7 thread flagged but did not run:

  1. The pure nose-breather assumption, applied to ALL five scenarios and all
     season x time-of-day cells -- not just the reference cases in
     outputs/sensitivity.csv. This is the assumption the rickshaw-puller
     finding hangs on.

  2. Garcia's Models 1B and 1C as a nasal-geometry uncertainty band. Garcia
     et al. 2015 report only one set of fitted coefficients (Model 1A), but
     state that olfactory deposition in Model 1B is about 0.50x and in Model 1C
     about 2.0x that of Model 1A, "nearly proportional to olfactory surface
     area" over 10-100 nm. We apply those ratios as a multiplicative band.
     (The paper also notes the small-particle end is super-proportional --
     1 nm deposition in 1C is 3.3x 1A -- so the +2.0x arm is if anything
     conservative. Our grid starts at 3 nm.)

  3. A combined band: geometry x inhalation-flow multiplier x kitchen
     concentration, to put a defensible range on each scenario's annual total.

Writes outputs/ next to this file. Does not touch the Day 4-7 outputs.
"""

import os
import sys

import numpy as np
import pandas as pd

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "..", "model")
sys.path.insert(0, MODEL_DIR)

import parameters as P          # noqa: E402
import olfactory_model as M     # noqa: E402
import run_model as R           # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")

# Garcia 2015: olfactory deposition relative to Model 1A.
GEOMETRY_MODELS = {
    "1B_small_olfactory_5.6cm2": 0.50,
    "1A_baseline_11.2cm2": 1.00,
    "1C_large_olfactory_22.0cm2": 2.00,
}


def run_all_cells(breather_type):
    """Full five-scenario x season x time-of-day run under one breathing
    assumption. Mirrors run_model.run() but takes the breather type."""
    cells, modes, scen, kitchen = R.load_inputs()
    d = M.size_grid()
    ambient = {(s, t): R.cell_distribution(d, cells, modes, s, t)
               for s in R.SEASONS for t in R.TIMES}
    kitchen_dist = R.kitchen_distribution(d)

    rows = []
    for _, sc in scen.iterrows():
        name = sc.scenario
        vent_lpm = float(sc.ventilation_m3_per_min) * 1000.0
        is_indoor = (name == P.INDOOR_SCENARIO)
        schedule = P.WORK_SCHEDULE_HOURS[name]
        for season in R.SEASONS:
            for tod in R.TIMES:
                c = kitchen_dist if is_indoor else ambient[(season, tod)]
                res = M.deposited_per_hour(c["pn_cm3"], d, c["dist"], vent_lpm,
                                           breather_type=breather_type)
                rows.append({
                    "breather_type": breather_type,
                    "scenario": name,
                    "season": season,
                    "time_of_day": tod,
                    "ventilation_l_per_min": vent_lpm,
                    "nasal_fraction": res["nasal_fraction"],
                    "deposited_particles_per_hour": res["deposited_per_hour"],
                    "exposure_hours_in_window": schedule[tod],
                    "deposited_particles_in_window":
                        res["deposited_per_hour"] * schedule[tod],
                    "input_confidence": R.input_confidence(
                        c["pn_source"], c["ufp_fraction_source"],
                        c["fine_mode_source"], is_indoor),
                })
    return pd.DataFrame(rows)


def daily_from_cells(df):
    daily = (df.groupby(["breather_type", "scenario", "season"], as_index=False)
             .agg(exposure_hours_per_day=("exposure_hours_in_window", "sum"),
                  deposited_particles_per_day=("deposited_particles_in_window", "sum")))
    daily["deposited_particles_per_year"] = daily.deposited_particles_per_day * 365.0
    return daily


def main():
    os.makedirs(OUT, exist_ok=True)

    # --- 1. breathing-route comparison, all scenarios -----------------------
    frames = [run_all_cells(bt) for bt in
              ("normal_nasal_augmenter", "nose_breather", "mouth_breather")]
    cells = pd.concat(frames, ignore_index=True)
    cells.to_csv(os.path.join(OUT, "breathing_route_by_cell.csv"), index=False)

    daily = daily_from_cells(cells)
    daily.to_csv(os.path.join(OUT, "breathing_route_daily.csv"), index=False)

    base = daily[daily.breather_type == "normal_nasal_augmenter"]
    nose = daily[daily.breather_type == "nose_breather"]
    cmp_ = base.merge(nose, on=["scenario", "season"], suffixes=("_base", "_nose"))
    cmp_["ratio"] = (cmp_.deposited_particles_per_day_nose
                     / cmp_.deposited_particles_per_day_base)
    cmp_[["scenario", "season", "deposited_particles_per_day_base",
          "deposited_particles_per_day_nose", "ratio"]].to_csv(
        os.path.join(OUT, "nose_breather_effect.csv"), index=False)

    # --- 2 & 3. uncertainty band on the annual total ------------------------
    # Baseline annual totals (normal nasal augmenter, Model 1A), averaged over
    # seasons with equal weight -- 73 days per season.
    ann = (base.groupby("scenario", as_index=False)
           .agg(deposited_particles_per_day=("deposited_particles_per_day", "mean")))
    ann["deposited_particles_per_year"] = ann.deposited_particles_per_day * 365.0

    # Multiplicative factors applied to the central estimate.
    #   geometry      0.50 - 2.00   (Garcia Models 1B / 1C)
    #   flow factor   0.90 - 1.14   (INHALATION_FLOW_MULTIPLIER 2.5 / 1.5)
    #   GSD           0.96 - 1.05
    # Kitchen concentration is an extra one-sided factor on the cook alone.
    band = []
    for _, r in ann.iterrows():
        lo = r.deposited_particles_per_year * 0.50 * 0.90 * 0.96
        hi = r.deposited_particles_per_year * 2.00 * 1.14 * 1.05
        if r.scenario == P.INDOOR_SCENARIO:
            lo *= P.KITCHEN_PN_RANGE_CM3[0] / P.KITCHEN_PN_CM3
            hi *= P.KITCHEN_PN_RANGE_CM3[1] / P.KITCHEN_PN_CM3
        band.append({
            "scenario": r.scenario,
            "central_particles_per_year": r.deposited_particles_per_year,
            "low_particles_per_year": lo,
            "high_particles_per_year": hi,
            "span_factor": hi / lo,
            "includes_kitchen_concentration_range":
                r.scenario == P.INDOOR_SCENARIO,
        })
    pd.DataFrame(band).to_csv(
        os.path.join(OUT, "annual_uncertainty_band.csv"), index=False)

    # Geometry band on the per-hour winter morning rush, for the chart.
    geo = []
    cell_base = cells[(cells.breather_type == "normal_nasal_augmenter")]
    for model, factor in GEOMETRY_MODELS.items():
        g = cell_base.copy()
        g["geometry_model"] = model
        g["deposited_particles_per_hour"] *= factor
        geo.append(g[["geometry_model", "scenario", "season", "time_of_day",
                      "deposited_particles_per_hour"]])
    pd.concat(geo, ignore_index=True).to_csv(
        os.path.join(OUT, "geometry_band_by_cell.csv"), index=False)

    # --- report -------------------------------------------------------------
    print("Nose-breather effect on particles per working day (winter):")
    w = cmp_[cmp_.season == "winter"].sort_values(
        "deposited_particles_per_day_nose", ascending=False)
    for _, r in w.iterrows():
        print(f"  {r.scenario:24s} {r.deposited_particles_per_day_base:.2e}"
              f" -> {r.deposited_particles_per_day_nose:.2e}"
              f"  ({r.ratio:.2f}x)")

    print("\nAnnual olfactory deposition, central and band (particles/year):")
    for b in sorted(band, key=lambda x: -x["central_particles_per_year"]):
        print(f"  {b['scenario']:24s} {b['central_particles_per_year']:.2e}"
              f"   [{b['low_particles_per_year']:.2e} - "
              f"{b['high_particles_per_year']:.2e}]"
              f"  span {b['span_factor']:.0f}x")
    print(f"\nWrote {OUT}/")


if __name__ == "__main__":
    main()
