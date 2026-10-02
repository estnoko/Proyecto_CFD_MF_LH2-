#!/usr/bin/env python3
"""
Polynomial fit of liquid hydrogen (LH2) density for OpenFOAM icoPolynomial EOS.

Fits:  rho(T) = a0 + a1*T + a2*T^2 + ...

Data:  Saturated liquid LH2 from NIST WebBook (22–33 K).
       Note: critical point of H2 is at Tc = 33.18 K, Pc = 13.0 bar.
       At 35 K the fluid is supercritical; the fit covers the saturated
       liquid range 22–33 K only.

Comparison with LN2 reference (from OpenFOAM case):
       rhoCoeffs<8> ( 1161.58 -4.595 0 0 0 0 0 0 )
       This is a 2-coefficient (linear) fit for liquid nitrogen.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── 1. NIST saturated liquid hydrogen data (20–33 K) ─────────────────────────
# Source: NIST WebBook, fluid H2 (parahydrogen), saturated liquid
# https://webbook.nist.gov  (H2, SatP, 20–33 K, 1 K step)
# Range corresponds to saturation T at 100 kPa (20.27 K) – 1200 kPa (33.88 K)
T_K = np.array([20.27, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 33.88])
rho_kgm3 = np.array([70.97, 70.05, 68.52, 67.14, 65.64, 64.00, 62.21, 60.24,
                      58.05, 55.59, 52.76, 49.37, 45.06, 38.10, 29.05])

T_range = np.linspace(T_K[0], T_K[-1], 400)

# ── 2. R^2 helper ─────────────────────────────────────────────────────────────
def r_squared(y_true, y_pred):
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    return 1.0 - ss_res / ss_tot

# ── 3. Fits for 1, 2, 3 coefficients ─────────────────────────────────────────
results = {}
print("=" * 65)
print("  Liquid H2 density polynomial fit  (NIST saturated, 20.27–33.88 K)")
print("  Model: rho(T) = a0 + a1*T + a2*T^2 + ...")
print("=" * 65)

for n_coef in [4, 5, 6, 7]:
    deg = n_coef - 1
    # np.polyfit returns highest-degree first → reverse to get [a0, a1, ...]
    coeffs = np.polyfit(T_K, rho_kgm3, deg)[::-1]
    rho_pred = np.polyval(coeffs[::-1], T_K)
    r2 = r_squared(rho_kgm3, rho_pred)

    # Pad to 8 coefficients for OpenFOAM
    of_coeffs = list(coeffs) + [0] * (8 - n_coef)
    of_str = " ".join(f"{c:.6g}" for c in of_coeffs)

    results[n_coef] = {
        "coeffs": coeffs,
        "r2": r2,
        "rho_pred_data": rho_pred,
        "rho_pred_range": np.polyval(coeffs[::-1], T_range),
    }

    print(f"\n  [{n_coef} coefficient(s)]  R² = {r2:.8f}")
    for i, c in enumerate(coeffs):
        print(f"    a{i} = {c:+.6g}")
    print(f"\n  OpenFOAM entry:")
    print(f"    equationOfState")
    print(f"    {{")
    print(f"        rhoCoeffs<8> ( {of_str} );")
    print(f"    }}")

# ── 4. Recommendation ─────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("  R² summary & recommendation")
print("=" * 65)
r2_vals = {n: v["r2"] for n, v in results.items()}
best_n = max(r2_vals, key=lambda k: r2_vals[k])
for n, r2 in r2_vals.items():
    marker = " ← recommended" if n == best_n else ""
    print(f"  {n} coef : R² = {r2:.8f}{marker}")
print(f"\n  → Recommended: {best_n} coefficient(s)")

# ── 5. Error table ─────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print(f"  {'T (K)':>8}  {'rho_NIST':>10}  {'4-coef':>8}  {'5-coef':>8}  {'6-coef':>8}  {'7-coef':>8}")
print(f"  {'':>8}  {'(kg/m³)':>10}  {'err %':>8}  {'err %':>8}  {'err %':>8}  {'err %':>8}")
print("  " + "-" * 62)
for i, (T, rho) in enumerate(zip(T_K, rho_kgm3)):
    errs = [100 * (results[n]["rho_pred_data"][i] - rho) / rho for n in [4, 5, 6, 7]]
    print(f"  {T:>8.2f}  {rho:>10.2f}  {errs[0]:>+8.3f}  {errs[1]:>+8.3f}  {errs[2]:>+8.3f}  {errs[3]:>+8.3f}")

# ── 6. Plot ───────────────────────────────────────────────────────────────────
colors = {4: "tab:red", 5: "tab:purple", 6: "tab:blue", 7: "tab:orange"}
labels = {4: "4 coef (cubic)", 5: "5 coef (quartic)", 6: "6 coef (quintic)", 7: "7 coef (sextic)"}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
fig.suptitle("Liquid H₂ density polynomial fit  (NIST saturated, 20.27–33.88 K)", fontsize=13)

# Left: density curves
ax1.plot(T_K, rho_kgm3, "ko", ms=7, zorder=5, label="NIST data")
for n in [4, 5, 6, 7]:
    ax1.plot(T_range, results[n]["rho_pred_range"],
             color=colors[n], lw=2, label=f"{labels[n]}  R²={r2_vals[n]:.6f}")
ax1.set_xlabel("Temperature (K)")
ax1.set_ylabel("Density (kg/m³)")
ax1.set_title("Density fit")
ax1.legend(fontsize=9)
ax1.grid(True, alpha=0.3)

# Right: residuals
ax2.axhline(0, color="k", lw=0.8)
for n in [4, 5, 6, 7]:
    err_pct = 100 * (results[n]["rho_pred_data"] - rho_kgm3) / rho_kgm3
    ax2.plot(T_K, err_pct, "o-", color=colors[n], ms=6, lw=2, label=labels[n])
ax2.set_xlabel("Temperature (K)")
ax2.set_ylabel("Relative error (%)")
ax2.set_title("Fit residuals")
ax2.legend(fontsize=9)
ax2.grid(True, alpha=0.3)

plt.tight_layout()
out_png = "lh2_density_fit.png"
plt.savefig(out_png, dpi=150)
print(f"\n  Figure saved → {out_png}")
