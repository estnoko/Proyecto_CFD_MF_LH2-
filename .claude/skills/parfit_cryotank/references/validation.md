# Validation — audit the data first, then score

## Step 0: integrate the measured field into an energy budget

Before the heat input is used for anything, integrate the experiment's own T(z,t)
and P(t) into U(t) − U(0) of the closed tank (fluid, interface height from total
mass, + a wall estimate reported separately) and compare dU/dt with the quoted Q.
Tools: `fit/kang_budget.py`, `fit/seo_budget.py`. **Validate the budget code on a
CFD case with a known inventory first** (trap 25): sample its T(z) at the
experiment's sensor heights and times and compare with `cryogen/inventory`.

Results so far (least-squares dU/dt through all profiles, fluid / +wall):

| test | quoted | implied | verdict |
|---|---|---|---|
| Kang LF30/50/80 | 16 / 21 / 29 W | 27 / 34 / 41 W | 1.4–1.7× — heat input is a fitted quantity (trap 23): calorimetry misses solid storage and vent sensible heat, so the quoted Q is a lower bound |
| Seo LF70 2.5 W | 2.5 | 2.20 / 2.41 | consistent (±0.4 W) |
| Seo LF50 1.2 W | 1.2 | 0.91 / 1.04 | consistent within the quantum |
| Seo LF30 1.0 W | 1.0 | 0.93 / 1.12 | consistent |
| Seo LF10 0.8 W | 0.8 | 0.67 / 0.92 | consistent |
| Seo LF70 1.7 W | 1.7 | 1.04 / 1.16 | **0.5–0.6 W low** — the low-heat anomaly of step 1b is in the energy too |
| Seo LF90 1.6 W | 1.6 | 1.21 / 1.28 | low (0.8×) |

The budget method itself reads +6–9 % high on SI_U060 (2-D field sampled at the
sensor heights), so the implied values are, if anything, upper bounds. Seo's
liquid thermocouples are on a 0.36 K quantum: ±0.12–0.35 W per 20-min interval,
so read the fitted slope, not single intervals.

## Step 1: audit the experimental data

Cryogenic tank papers from the 1990s–2010s are frequently only available as
plots, and the data in circulation is **digitized from figures**. Before any
temperature comparison, run this test:

```python
# every pairwise difference between two time columns should NOT be an
# exact multiple of a common quantum
import csv, numpy as np
rows = list(csv.DictReader(open(TZ_CSV)))
T = np.array([[float(r[c]) for c in COLS] for r in rows])
d = np.diff(np.unique(T.ravel())); d = d[d > 1e-9]
print(sorted(d)[:12])          # look for a repeated smallest increment q
# then: are all values integer multiples of q above the minimum?
```

In the Seo LF70 `Tz` file, **every** `T_20 - T_0` was an exact multiple of
0.03591121 K and all 54 unique values lay on a grid of q = 0.0035911 K (RMS
residual 0.7 mK). The "internally consistent" liquid set sat at exactly
0, 2, 4, 6 q — four points forming a straight line because the digitizer read
one marker column.

**Consequences to carry:**
- The readable resolution of that liquid column is ~0.36 K. Any claimed
  agreement of a t = 0 liquid *gradient* to 0.001 K is six pixels.
- Interleaved offsets of 0.2–0.5 K between alternating thermocouples are
  usually a feature of the *figure*, not two rakes.
- Also check for a calibration shift applied upstream in your own tooling, and
  whether its provenance still exists. A +0.532 K correction in this campaign
  traced to a file that no longer exists in the tree.

  **Recover it with a physical rule rather than guessing.** At t = 0 the tank is
  at its vented fixed point, so the liquid column is at saturation to within its
  superheat ΔT_ss, which is a tenth of a kelvin or two. The offset that puts the
  t = 0 *liquid* thermocouples on the saturation line therefore reconstructs the
  calibration shift. In this campaign that rule returns **+0.539 K against the
  historic +0.532 K — agreement to 7 mK**, which recovers the lost provenance.

  Two consequences worth carrying:
  - **Each test needs its own offset.** Across the six Seo tests the rule gives
    +0.54 to +0.99 K. Transplanting one test's shift to another leaves the ullage
    up to 0.45 K wrong.
  - **It is also a validity check.** Uncorrected, four of the six tests read
    *below* saturation in the vapour immediately above the interface, which is
    unphysical; after each test's own correction all six sit just above it.

  State the residual bias: the liquid is not exactly saturated but ΔT_ss above,
  so the offset carries an uncertainty of that order (0.14–0.39 K here) — which
  is inside the digitisation quantum anyway.
- **What survives:** discrepancies much larger than the quantum. A +2 K ullage
  error is real; a 0.02 K liquid gradient comparison never was.
- **The pressure record is digitised too.** Seo's late points give chord ratios
  alternating 85 % / 105 % between consecutive points — jitter of ~±100 Pa. Past
  the first few points judge on P_err, not on per-interval chords.

Also check how any band-average is defined. A length-weighted (trapezoidal)
mean over thermocouple positions is **not** the arithmetic mean of the readings
when the spacing is uneven — in the Seo vapour band the 20 mm gap between the
first two sensors dominates, and simple averaging gave 81.8 K where the correct
value is 80.90 K.

## Step 1b: sanity-check the experiment set before spending compute on it

When a paper reports several tests, compute the **pressurisation efficiency**
mean(dP/dt) / (Q / V_ullage) for each. It should rise monotonically with ullage
fraction (more dry wall feeds the vapour directly). Seo's six tests
(Pa·L·W⁻¹·s⁻¹): LF10 48, LF30 28, LF50 18, LF70 at 2.5 W 10.3, **LF70 at 1.7 W 2.3**,
**LF90 at 1.6 W 0.9**. The two low-heat tests are 4–5× less efficient than the
trend at fixed geometry. That may be genuine (a colder ullage and dry wall at
t = 0) or a different heat path in those tests; either way, **a case like that
must not gate a paper** — score it, report it, do not tune to it. Check the
paper's text for how the low heat load was produced.

## Step 2: define matched windows

Take the windows from the experiment's own sample times. The Seo LF70 2.5 W
record is 14 points from t = 7.47 s, with the **second point at 193.2 s** — so
nothing between 7.5 and 193 s can be validated at all. Seo's other records start
at 2.5–8 s and are sampled every ~190–200 s to ~3600 s (the low-heat file
`highLF_lowHeat_P.csv` is in **kPa and minutes**).

Windows used for LF70 2.5 W: 7.47–193.2, 193.2–378.6, 378.6–570.4 s, giving
experimental chords 38.37 / 21.42 / 15.67 Pa/s.

**Never quote a chord over a window the experiment does not span.** In a strongly
concave `P(t)`, a chord over 7.5–35 s read 85–90 Pa/s where the matched
7.5–193 s value was 35.6 — a factor 2.4 error that led to a wrong conclusion
twice in one campaign.

## Step 3: score

Two complementary metrics:

**Rate agreement** — chord `dP/dt` per window, as a percentage of experiment.
Diagnostic, because it localises *when* the model is wrong. Meaningful for the
first few windows only (digitisation jitter later).

**Pressure error, normalised** — `P_err / dP_range`, where `dP_range` is the
experimental pressure rise over the span compared. This is the acceptance
metric; 10–20 % is a defensible tolerance given the experimental uncertainty.

**Compare the raw curves. Do not anchor them at a common point.** Anchoring adds
a free offset. In the accepted Seo case the raw error *changes sign*
(+1016 Pa at 7 s → −699 Pa at 570 s), so anchoring at the first point shifted
everything down and turned a 7.2 % result into 12.2 %.

**State the span.** `dP_range` grows with the record, so the same absolute drift
reads as a smaller percentage on a longer span. Quote "x % on n of N points to
t_reach", and quote the full record when it exists.

Report overshoot and sustained rate separately, and never report a single-time
pressure agreement — that is cancellation between an early overshoot and a slow
later rise.

## Step 3b: score the temperature field — T(z) at the experiment's own times

Pressure is one number per instant and it can be right for the wrong reason: an
early overshoot cancelling a slow later rise, or the right total energy arriving
in the wrong place. The temperature field is where that shows. **Score both, and
report both** — `fit/temperature.py` is the companion to `fit/pressure.py`.

**The comparison is T against HEIGHT, at the experiment's own profile times.**
Not a single profile, not a time average. Seo gives `T(z)` at 0, 20, 40 and
60 min; Kang at 0, 20, 40, 60, 80 min and one late time that differs per file.
Those times, mapped onto the CFD clock by that case's own valve closure
(`CFD t = exp t + t_seal`), are the only ones that may be quoted.

**Three different "mean liquid temperatures" exist and they do not agree.**
Report all three; score only the matched pair.

| name | definition | use |
|---|---|---|
| CFD bulk | mass-weighted over the whole phase | the physical mean, and what the energy budget uses — but unmeasurable |
| CFD at the sensors | the CFD profile read at the thermocouple heights, averaged the same way | **the only like-for-like number; this is what is scored** |
| experiment | the thermocouples over the heights they span | |

**The average is length-weighted, never arithmetic.** Thermocouple spacing is
uneven, so the widest gap dominates: in the Seo vapour band the 20 mm gap
between the first two sensors gave 81.8 K by plain averaging where the
trapezoidal value is 80.90 K — a 0.9 K error from the averaging alone, larger
than most of the discrepancies being chased.

**Drop sensors the model puts in the other phase.** The interface moves, and a
sensor the paper lists as vapour can sit below the model's `z_int`. Comparing it
to liquid is a category error worth several kelvin.

**Quote the resolution with the number.** The Seo liquid column is digitised to a
0.36 K quantum and Kang's T-type sensors are ±0.6 K. A liquid agreement quoted
tighter than that is reading pixels.

### Reference result — what a passing pressure score does NOT buy you

Seo LF70 2.5 W, three profile times, CFD read at the sensors:

| case | P_err max | liquid RMS / bias | vapour RMS / bias |
|---|---|---|---|
| `SI_U060` converged-vented IC | **5.4 %** | 0.41 / **+0.38** K | 0.95 / +1.11 K |
| `SL_U060` cross-U IC | 5.4 % | 0.35 / +0.33 K | 0.92 / +1.08 K |
| `SA_U060` short-vent baseline | 18.3 % | **0.17 / +0.04 K** | 0.74 / +0.86 K |
| `SA_U060n` | 19.8 % | 0.38 / −0.34 K | **0.59 / +0.60 K** |

**The case with the best pressure has the worst liquid agreement, and the
ranking on temperature is close to the reverse of the ranking on pressure.**
That is not a contradiction and it must not be tuned away:

- The liquid bias of the accepted case, **+0.38 K, IS its fixed-point charge**
  (ΔT_ss = 0.37–0.39 K). The baseline scores better on the liquid precisely
  because it never charged — and it pays 18 % on the pressure for it. The charge
  sits just inside the 0.36 K quantum, so the thermocouples can neither confirm
  nor refute it; say so rather than claiming agreement.
- The vapour is **~1 K too warm on average and up to +2 K just above the
  interface**, falling to a few tenths at the roof — the CFD ullage is better
  mixed near the interface than the experiment. Moving heat to the roof at fixed
  Q_tot makes the *pressure* worse, not better, because it starves the side
  plume, so this is a residual to report, not a knob.
- The liquid warms **~2.5x too fast** over the sealed transient (CFD +0.7 K by
  2400 s against the experiment's +0.26 K) although the two start identical.
  Inside the quantum for the first 1200 s, outside it by 2400 s.

Report the pressure and the temperature side by side. A single table with
`P_err`, liquid RMS/bias and vapour RMS/bias per case is the honest summary, and
it is what stops a reader assuming the pressure agreement implies the rest.

## Reference result

Seo & Jeong LN2, LF 0.717, 2.5 W, converged-vented IC (the model's own fixed
point at the anchored U = 0.060), `Cint = 1`:

| | w1 | w2 | w3 | max % | RMS % | span |
|---|---|---|---|---|---|---|
| experiment | 38.37 Pa/s | 21.42 | 15.67 | — | — | |
| `SI_U060` (self-consistent IC) | 36.26 (94 %) | 16.83 (79 %) | 13.78 (88 %) | 7.3 | 4.8 | 4 pts, 570 s |
| `SI_U060` | | | | **5.0** | **3.5** | 9 pts, 1675 s |
| `SL_U060` (cross-U IC) | 35.55 (93 %) | 17.19 (80 %) | 13.55 (87 %) | **5.7** | **3.8** | 10 pts, 1897 s |
| `SA_U060` (short vent, baseline) | 23.51 (61 %) | 15.15 (71 %) | 12.72 (81 %) | 21.3 | 16.6 | 9 pts |

Residual signature: +3.0 % at 7 s (of the full-record range), zero crossing near
350 s, then a steady drift of −0.8 kPa per 1000 s — slightly fast early, slightly
slow late. Projected to the full 2545 s / 14-point record: ~6–6.5 % max. The
drift is the remaining structural discrepancy (below), not the IC.

**Wording for a paper:** the IC is *parameter-free* (generated by the model at the
anchored heat load), but its liquid charge (+0.37 K) is a **model prediction** that
the thermocouples can neither confirm nor refute (0.36 K quantum, unrecoverable
shift). Say so.

## Residual structural discrepancies to expect

Even at a passing pressure score, two temperature-side disagreements persisted
and are worth checking in any new tank:

1. **Near-surface gradient sign.** CFD vented states develop a *cold*
   evaporative skin (−0.08…−0.10 K over the top 5–6 mm); the experiment implied
   warm-on-top. A consequence: any "surface-step share of the total rise"
   diagnostic is **undefined** on a vented IC, because step and total rise are
   both negative. Do not quote it.
2. **Ullage stratification just above the interface.** The CFD ullage was +2.05 K
   too warm at the first vapour sensor but only +0.34 K at the top — i.e.
   far better mixed near the interface than the experiment. Note that moving
   heat to the roof at fixed `Q_tot` makes the *pressure* agreement worse, not
   better, because it starves the side plume.

## Multi-experiment validation (several fill levels / heat loads)

- One tank, one wall model: `U_ext` per test is set by that test's reported Q
  (Seo: U ∝ Q from the anchored LF70 point, then verified on the wall-flux
  function object). Nothing else changes between tests.
- Each test needs its **own** converged IC (`initialisation.md`); the fixed point
  scales with Q and the ullage/wall profile is that test's own t = 0 record.
- Score each on its own matched windows; report a table of max % / RMS % / span
  per test; do not average across tests.

## Step 4: look at every case, every day

Scoring one case tells you whether that case is right. A campaign needs the
weaker question asked continuously: **does this run still look like physics?**
Three tools, all read-only with respect to the cases (they must be: the runs
that go in the paper are still running, and a `postProcess` pass would write
time directories into them):

| tool | what it is for |
|---|---|
| `fit/seo_exp.py` | all six Seo tests behind one loader — pressure, Tz profiles, matched windows, and each test's own recovered thermocouple offset |
| `fit/casefields.py` | the interfacial structure no function object writes: radial T, U_r and U_z across the interface, where on the surface the phase change happens, mass-weighted mean liquid and vapour temperature, and an axial column taken off the mesh |
| `fit/kang_exp.py` | the Kang (2018) set behind the same interface — different tank, measured heat load per fill level, record starting at 2 bar |
| `fit/kang_budget.py` | energy budget of a Kang run from its own T(z,t) and P(t) (CoolProp): liquid, latent, vapour, wall estimate vs the quoted heat input — run before trusting any published Q_ext (trap 23) |
| `fit/caseview.py` | one nine-panel figure per case |
| `fit/pressure.py` | every P(t) comparison, scored: per-case figure, a campaign overview, `SCORES.md` |
| `fit/temperature.py` | the companion on the temperature field (step 3b): T(z) at the experiment's times, mean liquid and vapour T against time, `SCORES_T.md` |
| `fit/daily.py` | refreshes every figure and prints one triage table; `fit/daily.sh` is the cron wrapper |

**What the daily table is for.** Not scoring — triage. The columns that earn
their place are `lat%` (on a vented leg this IS the charge fraction, so
`dT_ss = dT/lat%` is in the next column), `gate` (the four budget terms, upper
case = inside its band), and `dt` (mean/p95 of the time step: below ~0.8 the run
is losing throughput to time-step collapses rather than to the Courant limit).

**Two things the figure must do and a naive one does not.**

- **Scale a vented leg's pressure to a real window.** The vent pins the ullage to
  a fraction of a pascal, and an autoscaled axis turns that into a dramatic slope
  on the sixth significant figure.
- **Find the valve closure from the pressure itself**, because the CFD-to-
  experiment clock offset is that time and it is not always the campaign's usual
  100 s. The end of the flat prefix is the closure — but a vented leg can drift
  *down* a few pascal over an hour (−32 Pa in 1170 s here), and a case cut from a
  vented parent begins its own probe record already sealed. Test the total rise
  first, then the prefix.

**Sanity check the means two ways.** The mass-weighted mean liquid temperature
from the written fields and `T_sat + H_L/(m_L c_p)` from the enthalpy inventory
are independent routes to the same number; they agree to 0.4 mK here. If they
diverge, the wedge factor or the enthalpy datum is wrong.
