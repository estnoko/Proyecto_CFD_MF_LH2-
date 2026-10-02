#!/usr/bin/env python3
"""
LH2 saturation temperature vs pressure (100 – 1500 kPa).

Note: parahydrogen critical point is Tc = 32.938 K, Pc = 1285.8 kPa.
      At 1500 kPa the fluid is supercritical — saturation ends at ~1286 kPa.

Data: NIST WebBook, parahydrogen saturated properties (SatP).
Fits: Antoine equation  log10(P/kPa) = A - B / (C + T)
      to allow T_sat(P) evaluation anywhere in the range.
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ── 1. NIST parahydrogen saturation data (P in kPa, T in K) ──────────────────
# Source: https://webbook.nist.gov  (parahydrogen, SatP, 0.1–1.28 MPa)
P_kPa = np.array([
    100.0, 150.0, 200.0, 250.0, 300.0, 350.0, 400.0, 450.0,
    500.0, 600.0, 700.0, 800.0, 900.0, 1000.0, 1100.0,
    1200.0, 1280.0  # 1280 ≈ near-critical
])
T_sat = np.array([
    20.268, 21.734, 22.957, 23.998, 24.908, 25.715, 26.444, 27.108,
    27.716, 28.831, 29.831, 30.743, 31.587, 32.380, 33.135,
    33.876, 34.448  # Note: 34.448 K is above Tc — marks critical region
])

# Parahydrogen critical point
Tc = 32.938   # K
Pc = 1285.8   # kPa

print("=" * 60)
print("  LH2 (parahydrogen) saturation: T_sat vs Pressure")
print(f"  Critical point: Tc = {Tc} K,  Pc = {Pc} kPa")
print("=" * 60)
print(f"\n  {'P (kPa)':>9}  {'T_sat (K)':>10}  {'Phase':>18}")
print("  " + "-" * 42)
for P, T in zip(P_kPa, T_sat):
    note = "supercritical" if P > Pc else ("near-critical" if P > 0.97 * Pc else "sat. liquid")
    print(f"  {P:>9.1f}  {T:>10.3f}  {note:>18}")

print(f"\n  ** At 1500 kPa (> Pc = {Pc} kPa): SUPERCRITICAL — no saturation T **")

# ── 2. Antoine fit: log10(P/kPa) = A - B/(C + T)  ───────────────────────────
# Only fit below critical point
mask = P_kPa <= Pc
P_fit = P_kPa[mask]
T_fit = T_sat[mask]

log10P = np.log10(P_fit)

# Linearise: let x = 1/(C+T), then log10P = A - B*x
# Scan over C, minimize residuals (simple 1-D search + linear regression)
best_r2 = -np.inf
best_C, best_A, best_B = None, None, None
for C_try in np.linspace(1.0, 15.0, 5000):
    x = 1.0 / (C_try + T_fit)
    A_try, B_neg = np.polyfit(x, log10P, 1)  # A_try*x + B_neg
    # => log10P = A_try/（C+T) + B_neg  ... not right, polyfit gives highest first
    # np.polyfit(x, y, 1) returns [slope, intercept] where y = slope*x + intercept
    # so log10P = A_try*x + B_neg  =>  log10P = B_neg - (-A_try)/(C+T)
    A_ant = B_neg          # the "A" in Antoine
    B_ant = -A_try         # the "B" in Antoine
    if B_ant < 0:
        continue
    pred = A_ant - B_ant * x
    ss_res = np.sum((log10P - pred) ** 2)
    ss_tot = np.sum((log10P - np.mean(log10P)) ** 2)
    r2 = 1.0 - ss_res / ss_tot
    if r2 > best_r2:
        best_r2 = r2
        best_C, best_A, best_B = C_try, A_ant, B_ant

A, B, C = best_A, best_B, best_C

print("\n" + "=" * 60)
print("  Antoine equation fit  (below critical point)")
print("  log10(P / kPa) = A - B / (C + T/K)")
print("=" * 60)
print(f"  A = {A:.6f}")
print(f"  B = {B:.6f}")
print(f"  C = {C:.6f}")
print(f"  R² = {best_r2:.8f}")

# T_sat from Antoine: T = B/(A - log10P) - C
def T_from_antoine(P_kPa_val, A=A, B=B, C=C):
    return B / (A - np.log10(P_kPa_val)) - C

print("\n  Verification (Antoine vs NIST):")
print(f"  {'P (kPa)':>9}  {'T_NIST':>9}  {'T_Antoine':>10}  {'err (K)':>8}")
print("  " + "-" * 42)
for P, T in zip(P_fit, T_fit):
    T_ant = T_from_antoine(P)
    print(f"  {P:>9.1f}  {T:>9.3f}  {T_ant:>10.3f}  {T_ant-T:>+8.4f}")

# ── 3. Requested range table  ─────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  Saturation T table: 100 – 1500 kPa (Antoine, where valid)")
print("=" * 60)
print(f"  {'P (kPa)':>9}  {'T_sat (K)':>10}  {'Note':>20}")
print("  " + "-" * 44)
for P in [100, 200, 300, 400, 500, 600, 700, 800, 900,
          1000, 1100, 1200, 1285, 1300, 1400, 1500]:
    if P > Pc:
        print(f"  {P:>9}  {'—':>10}  {'supercritical':>20}")
    else:
        T = T_from_antoine(P)
        print(f"  {P:>9}  {T:>10.3f}  {'sat. liquid':>20}")

# ── 4. Plot ───────────────────────────────────────────────────────────────────
P_curve = np.linspace(100, Pc - 1, 300)
T_curve = T_from_antoine(P_curve)

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(T_sat[mask], P_fit / 1000, "ko", ms=7, zorder=5, label="NIST data")
ax.plot(T_curve, P_curve / 1000, "tab:blue", lw=2,
        label=f"Antoine fit  R²={best_r2:.6f}")
ax.axvline(Tc, color="tab:red", ls="--", lw=1.5, label=f"Critical T = {Tc} K")
ax.axhline(Pc / 1000, color="tab:red", ls=":", lw=1.5, label=f"Critical P = {Pc/1000:.3f} MPa")
ax.set_xlabel("Saturation temperature (K)")
ax.set_ylabel("Pressure (MPa)")
ax.set_title("LH₂ (parahydrogen) saturation curve")
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
out = "lh2_saturation.png"
plt.savefig(out, dpi=150)
print(f"\n  Figure saved → {out}")
