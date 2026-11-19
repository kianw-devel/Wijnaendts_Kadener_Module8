# S18.5: Feedforward preparation

Requested drive: Ta=40 °C, Tb=16 °C, period=100 s (24–56 °C).
Measured historical slopes: χh=0.48724343, χc=0.19566755 °C/PWM; r=2.4902.
Ambient **23.52 °C is provisional**, taken from the earlier unpowered six-sensor average, not a new independent air measurement. Confirm/update it before running.

The GUI calculates u0=(Tset−Troom)/χh, leaves positive values unchanged, multiplies negative values by r, then applies the existing PWM clamp. No P or I feedback is added. The updated instructions do not require loading a curve file.

Predicted PWM range: **0.99–66.66**, inside ±255. For this ambient estimate the entire requested temperature range is above room temperature, so the predicted feedforward remains on the heating branch. This is a static prediction, not a guarantee of temperature tracking or safety margin. Existing temperature interlocks remain active.

![Predicted command](predicted_feedforward.png)

Saved command samples: [CSV](predicted_feedforward.csv). Reproduce with `python3 python/analysis/prepare_stage3.py`.
The [100 s feedforward result](feedforward/README.md) includes the selected three-cycle interval, tracking metrics, raw snapshot and plots.

The [initial P-only result](p_only/README.md) retains cycles 2–4 at Kp=1.

The [initial PI result](pi_initial/README.md) retains cycles 3–5 at Kp=1, Ki=0.08.

## Initial 100 s comparison

| Mode | Mean TEC (°C) | Amplitude (°C) | Lag (s) | RMS tracking error (°C) |
|---|---:|---:|---:|---:|
| FEEDFORWARD | 40.77 | 3.98 | 21.35 | 11.07 |
| P_ONLY | 30.27 | 1.89 | 19.03 | 14.62 |
| PI | 39.99 | 3.55 | 32.53 | 12.67 |

Same-Kp PI removes most mean droop but increases lag relative to P-only in these initial trials. None achieves the requested 16 °C amplitude. No trial saturates. Selected intervals retain some drift; these are initial results, not the completed tuning or multi-period study.

The [initial PI result](pi_kp2/README.md) retains cycles 2–4 at Kp=2, Ki=0.08.

## Further PI tuning

See the [all-trial audit and final Kp=20, Ki=0.5 comparison](tuning/README.md), including temperature-margin limitations.

## Next period pilot

[200 s PI pilot settings](period_200s/README.md): start with Kp=20, Ki=0.5; reduce Tb to 15 °C for nominal temperature headroom. This revises the common-drive comparison; earlier Tb=16 °C results remain tuning evidence.

## Updated S18.5–S18.8 tables

See the [updated comparison](updated_comparison/README.md) for the new table definitions and remaining requirements.

## Recorded 200 s PI

[First-three-cycle result](period_200s/results/README.md): Kp=20, Ki=0.5, Ta=40 °C, Tb=14 °C. Startup in cycle 1 is retained and labeled. Future selections use the first three repeatable cycles, without routinely waiting for additional cycles.

## Recorded 300 s PI

[First-three-cycle result](period_300s/results/README.md): Kp=20, Ki=0.5, Ta=40 °C, Tb=14 °C. Cycle 1 includes startup and brief positive PWM saturation.

## 100 s feedforward at revised amplitude

[Revised feedforward result](feedforward_tb14/README.md): Ta=40 °C, Tb=14 °C; earliest approximately repeatable interval is cycles 3–5, with residual mean drift documented.

## 100 s P-only at revised amplitude

[Revised P-only result](p_only_tb14/README.md): Ta=40 °C, Tb=14 °C; earliest approximately repeatable interval is cycles 1–3.

## 100 s PI at revised amplitude

[Revised PI result](pi_tb14/README.md): Ta=40 °C, Tb=14 °C; earliest approximately repeatable interval is cycles 2–4.

## Matching revised-amplitude comparison

[Feedforward/P/PI comparison at Tb=14 °C](comparison_tb14/README.md), with period comparison and documented startup/drift limitations.

## Updated settled 300 s result

[November 18 cycles 2–4](period_300s/settled_results/README.md) now provide three approximately repeatable 300 s PI cycles, replacing the startup-inclusive fit for settled comparisons. No further 300 s PI measurement is needed.

## Focused simulator comparison

[Same-Kp P/PI exported runs, plot and metrics](focused_simulation/README.md) are now saved. Integral action improves mean and amplitude tracking but increases phase lag slightly.
