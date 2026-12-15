"""
Every figure in the top-level README, drawn from the output CSVs.

    python3 figures.py        # writes figures/*.png

Reads ../model/outputs/, ../data/ and ./outputs/. Writes ./figures/.
Needs numpy, pandas and matplotlib.

Nothing here computes a result. Each figure reads a committed CSV, so a figure
can never disagree with the tables -- if a number in a chart looks wrong, the
CSV is wrong. Estimated and extrapolated quantities are drawn differently from
measured ones everywhere they appear; see the hatch and dashed-line conventions
below.
"""

import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_OUT = os.path.join(HERE, "..", "model", "outputs")
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "outputs")
FIG = os.path.join(HERE, "figures")

sys.path.insert(0, os.path.join(HERE, "..", "model"))
import olfactory_model as M            # noqa: E402  (path set above)
import parameters as P                 # noqa: E402

# Validated categorical slots (light surface) from the project's palette note.
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac")
INK, INK2, GRID = "#191919", "#666666", "#d8d8d8"
HATCH = "////"          # marks an estimated or extrapolated quantity

SEASON_ORDER = ["winter", "spring", "summer", "monsoon", "autumn"]
COOL, WARM = {"winter", "autumn"}, {"spring", "summer", "monsoon"}


def style():
    plt.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white",
        "font.size": 10, "font.family": "DejaVu Sans",
        "axes.edgecolor": GRID, "axes.labelcolor": INK2,
        "xtick.color": INK2, "ytick.color": INK2,
        "axes.titlecolor": INK, "axes.titlesize": 12,
        "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.titlepad": 14, "axes.grid": False,
        "xtick.direction": "out", "ytick.direction": "out",
        "legend.frameon": False, "figure.dpi": 150,
    })


def despine(ax, keep=("left", "bottom")):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(side in keep)


def save(fig, name):
    os.makedirs(FIG, exist_ok=True)
    path = os.path.join(FIG, name)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  wrote figures/{name}")


# ---------------------------------------------------------------------------
# 1. The curve everything rests on
# ---------------------------------------------------------------------------

def fig_deposition_curve():
    """Olfactory deposition efficiency against particle diameter, at each
    scenario's inhalation flow. The one physical relationship behind all three
    findings."""
    d = np.logspace(np.log10(1.0), np.log10(560.0), 400)
    flows = [(24.0, "24 L/min  ·  traffic police, vendor, cook", BLUE, "-"),
             (52.0, "52 L/min  ·  construction worker", ORANGE, "--"),
             (100.0, "100 L/min  ·  cycle-rickshaw puller", AQUA, "--")]

    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.axvspan(19, 39, color=YELLOW, alpha=0.16, lw=0, zorder=0)
    ax.text(27, 1.35e-5, "Delhi's fitted\nultrafine modes\n19–39 nm",
            ha="center", va="bottom", fontsize=8.5, color="#8a6200")

    for q, label, colour, ls in flows:
        eff = M.olfactory_deposition_efficiency(d, q)
        ax.plot(d, eff, color=colour, lw=2.0, ls=ls, label=label, zorder=3)

    ax.axvline(100, color=INK2, lw=1.0, ls=(0, (2, 3)), zorder=1)
    ax.text(115, 1.6e-2, "100 nm — top of Garcia's\nfitted range; beyond\nthis the curve is\nextrapolated",
            fontsize=8.5, color=INK2, va="top")

    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(1, 560); ax.set_ylim(8e-6, 0.06)
    ax.set_xlabel("Particle diameter (nm)")
    ax.set_ylabel("Olfactory deposition efficiency\n(% of inhaled particles)")
    ax.set_title("Only the smallest particles reach the olfactory region")
    ax.set_xticks([1, 3, 10, 30, 100, 300])
    ax.set_xticklabels(["1", "3", "10", "30", "100", "300"])
    ax.set_yticks([1e-5, 1e-4, 1e-3, 1e-2])
    ax.set_yticklabels(["0.001%", "0.01%", "0.1%", "1%"])
    ax.grid(axis="both", color=GRID, lw=0.6, alpha=0.6, zorder=0)
    despine(ax)
    handles = [Line2D([], [], color=c, lw=2.0, ls=ls, label=l)
               for _, l, c, ls in flows]
    handles.append(Line2D([], [], color=INK2, lw=1.0, ls=(0, (2, 3)),
                          label="dashed curves are extrapolated beyond "
                                "Garcia's 15–30 L/min fit"))
    ax.legend(handles=handles, loc="lower left", fontsize=8.5,
              labelcolor=INK, bbox_to_anchor=(-0.01, -0.02))
    fig.text(0.0, -0.06,
             "Garcia et al. 2015 Eqs 1–3, Model 1A (olfactory area 11.2 cm²). "
             "Efficiency falls about a hundredfold from 1 nm to 100 nm.\n"
             "Source: model/outputs/deposition_efficiency_curves.csv",
             fontsize=8, color=INK2, ha="left")
    save(fig, "1_deposition_curve.png")


# ---------------------------------------------------------------------------
# 2. Finding 1 — effort does not buy deposition
# ---------------------------------------------------------------------------

def fig_effort_bridge():
    """Traffic policeman to rickshaw puller, one factor at a time."""
    c = pd.read_csv(os.path.join(MODEL_OUT, "olfactory_deposition_by_cell.csv"))
    cell = c[(c.season == "winter") & (c.time_of_day == "morning_rush")]
    tp = cell[cell.scenario == "traffic_police"].iloc[0]
    rp = cell[cell.scenario == "cycle_rickshaw_puller"].iloc[0]

    air = rp.ventilation_l_per_min / tp.ventilation_l_per_min
    route = rp.nasal_fraction / tp.nasal_fraction
    effy = (rp.olfactory_deposition_efficiency
            / tp.olfactory_deposition_efficiency)

    start = tp.deposited_particles_per_hour
    steps = [("Traffic\npoliceman", start, BLUE, None),
             ("…breathes 4.2×\nthe air", start * air, AQUA, f"×{air:.2f}"),
             ("…but half goes\nthrough his mouth", start * air * route,
              ORANGE, f"×{route:.2f}"),
             ("Cycle-rickshaw\npuller", rp.deposited_particles_per_hour,
              BLUE, f"×{effy:.2f}")]
    arrow_colour = {1: AQUA, 2: ORANGE, 3: ORANGE}

    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    xs = np.arange(len(steps))
    for i, (label, value, colour, mult) in enumerate(steps):
        ax.bar(i, value / 1e7, width=0.58, color=colour,
               edgecolor="white", linewidth=2.0, zorder=3)
        ax.text(i, value / 1e7 + 0.10, f"{value/1e7:.2f}", ha="center",
                va="bottom", fontsize=11, color=INK, fontweight="bold")
        if mult:
            ax.annotate("", xy=(i - 0.32, value / 1e7 + 0.62),
                        xytext=(i - 0.68, steps[i - 1][1] / 1e7 + 0.62),
                        arrowprops=dict(arrowstyle="->",
                                        color=arrow_colour[i], lw=1.6,
                                        connectionstyle="arc3,rad=-0.25"),
                        zorder=5)
            ax.text(i - 0.5, max(value, steps[i - 1][1]) / 1e7 + 0.80, mult,
                    ha="center", va="bottom", fontsize=11,
                    color=arrow_colour[i], fontweight="bold", zorder=5)
    ax.text(3, rp.deposited_particles_per_hour / 1e7 + 0.42,
            "…and faster air\ndeposits less\nefficiently", ha="center",
            va="bottom", fontsize=8.5, color=ORANGE)

    ax.axhline(start / 1e7, color=BLUE, lw=1.0, ls=(0, (3, 3)), zorder=1)
    ax.set_xticks(xs)
    ax.set_xticklabels([s[0] for s in steps], fontsize=9.5, color=INK)
    ax.set_ylim(0, 6.6)
    ax.set_ylabel("Particles deposited on the olfactory region\n"
                  "per hour  (×10⁷)")
    ax.set_title("Working four times as hard moves 5% more particles "
                 "to the olfactory region")
    ax.tick_params(axis="x", length=0, pad=6)
    ax.grid(axis="y", color=GRID, lw=0.6, alpha=0.6, zorder=0)
    despine(ax)
    fig.text(0.0, -0.08,
             "Winter morning rush, the two scenarios' own rows. The two middle "
             "factors are consequences of the same exertion that supplies the "
             "extra air,\nand together they cancel 95% of it. The route factor "
             "is ICRP 66's heavy-exercise value; under a pure nose-breather "
             "assumption it\nbecomes ×1.00 and the puller's deposition doubles. "
             "Source: model/outputs/olfactory_deposition_by_cell.csv",
             fontsize=8, color=INK2, ha="left")
    save(fig, "2_effort_bridge.png")


# ---------------------------------------------------------------------------
# 3. Finding 2 — the seasonal order is not the pollution order
# ---------------------------------------------------------------------------

def fig_season_order():
    """Particle number beside olfactory deposition, as two panels on their own
    scales. Never one chart with two y-axes."""
    seas = pd.read_csv(os.path.join(DATA, "delhi_pn_by_season.csv"))
    c = pd.read_csv(os.path.join(MODEL_OUT, "olfactory_deposition_by_cell.csv"))
    w = c[(c.environment != "indoor") & (c.exposure_hours_in_window > 0)
          & (c.scenario == "traffic_police")]
    dep = (w.groupby("season")
            .apply(lambda g: np.average(g.deposited_particles_per_hour,
                                        weights=g.exposure_hours_in_window),
                   include_groups=False))

    pn = seas.set_index("season").pn_mean_cm3.reindex(SEASON_ORDER) / 1000.0
    dep = dep.reindex(SEASON_ORDER) / 1e7
    colours = [ORANGE if s in WARM else BLUE for s in SEASON_ORDER]

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.6))
    for ax, vals, title, unit, fmt in [
            (axes[0], pn, "What Delhi's air contains",
             "Mean particle number concentration\n(thousand particles cm⁻³)",
             "{:.1f}"),
            (axes[1], dep, "What reaches the olfactory region",
             "Deposited per hour worked\n(×10⁷ particles)", "{:.2f}")]:
        order = vals.sort_values(ascending=False)
        cols = [ORANGE if s in WARM else BLUE for s in order.index]
        ax.barh(range(len(order)), order.values, color=cols, height=0.62,
                edgecolor="white", linewidth=2.0, zorder=3)
        ax.set_yticks(range(len(order)))
        ax.set_yticklabels([s.capitalize() for s in order.index], color=INK)
        ax.invert_yaxis()
        for i, v in enumerate(order.values):
            ax.text(v * 1.02, i, fmt.format(v), va="center", fontsize=9.5,
                    color=INK, fontweight="bold")
        ax.set_xlim(0, order.values.max() * 1.22)
        ax.set_title(title)
        ax.set_xlabel(unit)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color=GRID, lw=0.6, alpha=0.6, zorder=0)
        despine(ax)

    fig.suptitle("Delhi's dirtiest season is not its worst season for the "
                 "nose-to-brain route", x=0.0, ha="left", fontsize=13,
                 fontweight="bold", y=1.19)
    fig.legend(handles=[Patch(facecolor=BLUE, label="Cool season "
                              "(winter, autumn) — larger particles, ~65 nm median"),
                        Patch(facecolor=ORANGE, label="Warm season "
                              "(spring, summer, monsoon) — smaller, ~40 nm median")],
               loc="upper left", bbox_to_anchor=(0.0, 1.13), ncol=2,
               fontsize=8.5, labelcolor=INK)
    fig.text(0.0, -0.20,
             "Traffic policeman, each season averaged over the hours he actually "
             "works. Winter has the most particles and spring and summer deposit "
             "about 59%\nmore of them, because warm-season aerosol is younger and "
             "smaller and the deposition curve rewards small diameters steeply. "
             "Within each band\nthe order does follow concentration, so both "
             "effects are real and separable. Sources: data/delhi_pn_by_season.csv, "
             "model/outputs/olfactory_deposition_by_cell.csv",
             fontsize=8, color=INK2, ha="left")
    fig.subplots_adjust(wspace=0.45)
    save(fig, "3_season_order.png")


# ---------------------------------------------------------------------------
# 4. Finding 3 — annual totals and what we do not know about them
# ---------------------------------------------------------------------------

def fig_annual_band():
    band = pd.read_csv(os.path.join(OUT, "annual_uncertainty_band.csv"))
    band = band.sort_values("central_particles_per_year", ascending=False)
    labels = {"construction_worker": "Construction worker",
              "street_vendor": "Street vendor",
              "traffic_police": "Traffic policeman",
              "indoor_cook": "Indoor cook  (estimated inputs)",
              "cycle_rickshaw_puller": "Cycle-rickshaw puller"}

    fig, ax = plt.subplots(figsize=(9.4, 4.6))
    for i, r in enumerate(band.itertuples()):
        indoor = r.scenario == "indoor_cook"
        ax.plot([r.low_particles_per_year / 1e10,
                 r.high_particles_per_year / 1e10], [i, i],
                color=ORANGE if indoor else BLUE, lw=2.0, alpha=0.45,
                solid_capstyle="round", zorder=2)
        for x in (r.low_particles_per_year, r.high_particles_per_year):
            ax.plot([x / 1e10], [i], marker="|", ms=9, mew=2.0,
                    color=ORANGE if indoor else BLUE, zorder=3)
        ax.plot([r.central_particles_per_year / 1e10], [i], marker="o", ms=10,
                color=ORANGE if indoor else BLUE, mec="white", mew=2.0,
                zorder=4)
        ax.text(r.central_particles_per_year / 1e10, i - 0.30,
                f"{r.central_particles_per_year/1e10:.1f}", ha="center",
                va="bottom", fontsize=9.5, color=INK, fontweight="bold")

    ax.set_yticks(range(len(band)))
    ax.set_yticklabels([labels[s] for s in band.scenario], color=INK)
    ax.set_ylim(len(band) - 0.4, -0.75)
    ax.set_xscale("log")
    ax.set_xlim(0.4, 40)
    ax.set_xticks([0.5, 1, 2, 5, 10, 20])
    ax.set_xticklabels(["0.5", "1", "2", "5", "10", "20"])
    ax.set_xlabel("Particles deposited on the olfactory region per year  (×10¹⁰)")

    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID, lw=0.6, alpha=0.6, zorder=0)
    despine(ax)
    ax.legend(handles=[
        Line2D([], [], color=BLUE, marker="o", ms=9, mec="white", mew=2, lw=2,
               alpha=0.7, label="Outdoor worker — central estimate and band"),
        Line2D([], [], color=ORANGE, marker="o", ms=9, mec="white", mew=2,
               lw=2, alpha=0.7,
               label="Indoor cook — all inputs estimated, band 31× wide")],
        loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2, fontsize=8.5,
        labelcolor=INK)
    ax.set_title("The four outdoor workers differ by a factor of 2.1; "
                 "the cook could be anywhere", fontsize=12.5, loc="left",
                 color=INK, fontweight="bold", pad=14)
    fig.text(0.0, -0.22,
             "Bands combine nasal geometry (×0.50–×2.00), the inhalation-flow "
             "multiplier (×0.90–×1.14) and mode width (×0.96–×1.05), plus the "
             "kitchen\nconcentration range (×0.53–×3.00) for the cook alone. They "
             "exclude the breathing-route question, the campus-versus-roadside "
             "question, and the\nsub-10 nm kitchen mode — which on its own would be "
             "worth ×10 to ×21 on the cook and is deliberately left out so it cannot "
             "read as symmetric.\nThe cook ranks fourth despite the highest hourly "
             "rate, because she is exposed for three hours a day. "
             "Source: analysis/outputs/annual_uncertainty_band.csv",
             fontsize=8, color=INK2, ha="left")
    save(fig, "4_annual_band.png")


# ---------------------------------------------------------------------------
# 5. What is measured and what is not
# ---------------------------------------------------------------------------

def fig_provenance():
    """Every ambient cell, coloured by how much of its input was read from a
    source rather than constructed."""
    cells = pd.read_csv(os.path.join(DATA,
                                     "delhi_pn_by_season_timeofday.csv"))
    times = ["morning_rush", "midday", "evening_rush", "late_night"]
    tlabel = ["Morning rush\n07–10", "Midday\n11–15",
              "Evening rush\n19–22", "Late night\n01–04"]
    rank = {"measured": 3, "derived": 2, "estimated_upper_bound": 1,
            "estimated": 0}
    cmap = {3: AQUA, 2: BLUE, 1: YELLOW, 0: "#e8e8e8"}

    fig, axes = plt.subplots(1, 2, figsize=(10.2, 3.9))
    for ax, col, title in [(axes[0], "pn_source",
                            "Particle number concentration"),
                           (axes[1], "ufp_fraction_source",
                            "Ultrafine (<100 nm) fraction")]:
        for yi, season in enumerate(SEASON_ORDER):
            for xi, t in enumerate(times):
                row = cells[(cells.season == season)
                            & (cells.time_of_day == t)].iloc[0]
                k = rank[row[col]]
                ax.add_patch(plt.Rectangle((xi + 0.06, yi + 0.06), 0.88, 0.88,
                                           facecolor=cmap[k], edgecolor="white",
                                           linewidth=2.0,
                                           hatch=HATCH if k <= 1 else None))
        ax.set_xlim(0, 4); ax.set_ylim(0, 5)
        ax.set_xticks(np.arange(4) + 0.5)
        ax.set_xticklabels(tlabel, fontsize=8.5, color=INK)
        ax.set_yticks(np.arange(5) + 0.5)
        ax.set_yticklabels([s.capitalize() for s in SEASON_ORDER], color=INK)
        ax.invert_yaxis()
        ax.set_title(title, fontsize=11)
        ax.tick_params(length=0)
        despine(ax, keep=())

    fig.suptitle("Of the twenty ambient cells, four rest on fully measured "
                 "inputs", x=0.0, ha="left", fontsize=13, fontweight="bold",
                 y=1.12)
    fig.legend(handles=[
        Patch(facecolor=AQUA, label="Measured — stated in Gani et al. 2020"),
        Patch(facecolor=BLUE, label="Derived — arithmetic on two measured values"),
        Patch(facecolor=YELLOW, hatch=HATCH,
              label="Upper bound — the paper names the peak hour, not its value"),
        Patch(facecolor="#e8e8e8", hatch=HATCH,
              label="Estimated — interpolated inside a measured range")],
        loc="upper left", bbox_to_anchor=(0.0, 1.07), ncol=2, fontsize=8.5,
        labelcolor=INK)
    fig.text(0.0, -0.17,
             "Hatching marks anything this project constructed. Seven concentrations "
             "are measured, four are upper bounds and nine are interpolations; five "
             "ultrafine\nfractions are measured and two derived. Every interpolated "
             "cell was checked to fall inside its season's measured hourly range and "
             "inside the paper's\nmeasured hourly ultrafine range, so none floats free "
             "— but none is read from the data either. Digitising Gani's Figure 3 "
             "would turn thirteen of these\ncells measured and is the single highest-"
             "value fix available. Source: data/delhi_pn_by_season_timeofday.csv",
             fontsize=8, color=INK2, ha="left")
    fig.subplots_adjust(wspace=0.35)
    save(fig, "5_provenance.png")


if __name__ == "__main__":
    style()
    print("Writing figures/")
    fig_deposition_curve()
    fig_effort_bridge()
    fig_season_order()
    fig_annual_band()
    fig_provenance()
    print("done")
