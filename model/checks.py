"""
Self-checks. Run `python3 checks.py` from this directory.

These verify the implementation against values Garcia et al. 2015 report in
their own text, and check the internal consistency of the scenario results.
Days 8-10 should re-run this after changing any parameter.
"""

import sys

import numpy as np

import olfactory_model as M
import parameters as P

FAILURES = []


def check(name, got, expected, tol, unit=""):
    ok = abs(got - expected) <= tol
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {name}: got {got:.4g}{unit}, expected {expected:.4g}{unit} "
          f"(tol {tol:.3g})")
    if not ok:
        FAILURES.append(name)


print("Diffusivity against Garcia Table 1")
for d_nm, d_pub in M.GARCIA_TABLE1:
    got = float(M.diffusivity_cm2_s(d_nm))
    check(f"D({d_nm:g} nm)", got, d_pub, 0.04 * d_pub, " cm2/s")
print(f"  calibration factor applied to Stokes-Einstein: "
      f"{M.DIFFUSIVITY_CALIBRATION:.4f}")

print("\nGarcia Eq 1, total nasal deposition at 15 L/min (paper's stated values)")
check("eta(1 nm)", float(M.total_nasal_deposition(1.0, 15.0)), 0.65, 0.02)
check("eta(12.92 nm)", float(M.total_nasal_deposition(12.92, 15.0)), 0.04, 0.01)
check("eta(100 nm)", float(M.total_nasal_deposition(100.0, 15.0)), 0.003, 0.001)

print("\nGarcia Eq 3, olfactory deposition efficiency at 15 L/min")
check("eta_olf(2 nm)", float(M.olfactory_deposition_efficiency(2.0, 15.0)),
      0.0093, 0.0015)
check("eta_olf(5 nm)", float(M.olfactory_deposition_efficiency(4.64, 15.0)),
      0.0046, 0.0008)
check("eta_olf(100 nm)", float(M.olfactory_deposition_efficiency(100.0, 15.0)),
      0.0001, 0.00005)

print("\nGarcia Eq 2, olfactory share of deposited particles for 10-100 nm")
f0 = [float(M.olfactory_fraction_of_deposited(d, 15.0)) for d in (10, 30, 100)]
check("F0(10-100 nm) mean", float(np.mean(f0)), 0.055, 0.015)
print(f"  F0 asymptote (large particles) = {P.GARCIA_F0['a']:.3f}; "
      f"olfactory area fraction = {P.OLFACTORY_AREA_CM2 / P.NASAL_AREA_CM2:.3f}")

print("\nICRP 66 nasal fractions at the activity levels ICRP tabulates")
check("sleep, 7.5 L/min", M.nasal_fraction(7.5), 1.00, 0.001)
check("sitting, 9 L/min", M.nasal_fraction(9.0), 1.00, 0.001)
check("light exercise, 25 L/min", M.nasal_fraction(25.0), 1.00, 0.001)
check("heavy exercise, 50 L/min", M.nasal_fraction(50.0), 0.50, 0.001)
check("mouth breather, light exercise",
      M.nasal_fraction(25.0, "mouth_breather"), 0.40, 0.001)
check("nose breather, heavy exercise",
      M.nasal_fraction(50.0, "nose_breather"), 1.00, 0.001)

print("\nDistribution machinery")
d = M.size_grid()
dist = M.build_distribution(d, [{"cmd_nm": 30.0, "gsd": 1.7, "number_fraction": 1.0}])
check("unit lognormal integrates to 1", float(np.trapezoid(dist, np.log(d))),
      1.0, 1e-6)
f_fine, ok = M.solve_mode_split(d, 35.0, 120.0, 0.65)
got = M.ufp_fraction_of(d, M.build_distribution(d, [
    {"cmd_nm": 35.0, "gsd": P.GSD_ULTRAFINE_MODE, "number_fraction": f_fine},
    {"cmd_nm": 120.0, "gsd": P.GSD_ACCUMULATION_MODE, "number_fraction": 1 - f_fine}]))
check("mode split reproduces a 0.65 UFP fraction", got, 0.65, 0.002)

print("\nKitchen mass cross-check (609 ug/m3 PM2.5 is a mass measurement;")
print("the kitchen scenario is run in number terms, so this is a sanity test only)")
kdist = M.build_distribution(d, P.KITCHEN_MODES)
for pn in (P.KITCHEN_PN_RANGE_CM3[0], P.KITCHEN_PN_CM3, P.KITCHEN_PN_RANGE_CM3[1]):
    mass = M.mass_concentration_ug_m3(pn, d, kdist)
    print(f"  N = {pn:,.0f} cm-3 at rho = {P.PARTICLE_DENSITY_G_CM3} g/cm3 "
          f"-> {mass:,.0f} ug/m3 PM2.5")
print(f"  measured kitchen PM2.5 = {P.KITCHEN_PM25_UG_M3:,.0f} ug/m3 "
      f"(Balakrishnan 2013, 24-h average)")

print("\nMonotonicity: olfactory efficiency should fall with particle size")
eff = M.olfactory_deposition_efficiency(np.array([1, 3, 10, 30, 100, 300.0]), 24.0)
mono = bool(np.all(np.diff(eff) < 0))
print(f"  [{'PASS' if mono else 'FAIL'}] efficiency decreasing over 1-300 nm: "
      + ", ".join(f"{e:.2e}" for e in eff))
if not mono:
    FAILURES.append("monotonicity")

print("\n" + ("ALL CHECKS PASSED" if not FAILURES
             else f"{len(FAILURES)} CHECK(S) FAILED: {FAILURES}"))
sys.exit(1 if FAILURES else 0)
