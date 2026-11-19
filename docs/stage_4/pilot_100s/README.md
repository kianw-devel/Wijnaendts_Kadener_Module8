# S18.9: 100 s measured pilot

PI: Ta=40 °C, Tb=14 °C, Kp=20 PWM/°C, Ki=0.5 PWM/(°C s). Fit cycles **11–15**, Arduino **1047.060–1547.060 s**, after consecutive settling comparisons 9 and 10. Additional cycles remain in the snapshot; they were not used to select a prettier fit.

Working criteria: successive-cycle mean change ≤0.10 °C, amplitude change ≤5%, phase change ≤0.05 rad for two consecutive comparisons, with amplitude/residual-RMS ≥5 and residual inspection. These practical criteria were proposed before this run but are not instructor-specified. Retained T1–T4 meet the cycle-change tests throughout cycles 11–15. T5 misses the mean-change test at cycle 14 (0.105 °C); retain it as exploratory rather than claiming a full five-cycle pass.

| Sensor | Mean (°C) | Amplitude (°C) | Cycle amplitude SD (°C) | Lag from T1 (rad) | Residual RMS (°C) |
|---|---:|---:|---:|---:|---:|
| T1 | 37.311 | 5.931 | 0.014 | 0.000 | 0.065 |
| T2 | 35.785 | 3.638 | 0.018 | 0.472 | 0.072 |
| T3 | 34.820 | 2.202 | 0.019 | 0.969 | 0.086 |
| T4 | 33.832 | 1.316 | 0.016 | 1.547 | 0.102 |
| T5 | 33.146 | 0.828 | 0.008 | 1.896 | 0.104 |

Error bars show sample SD across five single-cycle fits, not total uncertainty or independent-sample standard error. They represent observed repeatability; systematic calibration/contact errors, ambient drift, correlated residuals and position errors remain. Full cycle means/phases and residuals are saved to test the chosen tolerances against observed variation rather than treating 0.10 °C as a universal physical limit.

![History](history.png)

![Per-sensor fits and residuals](sensor_fits.png)

![Spatial amplitudes and phases](spatial_pilot.png)

For retained T1–T4, B4/B1=0.222 and lag=1.547 rad. Compare with planning targets 1/e≈0.368 and 0.5–2 rad; these are planning targets, not fit constraints. T1–T3 alone may provide a more balanced primary span. Confirm with the 200 s pilot before changing positions.

The repaired T3 trace no longer shows the large disturbances seen in the historical pilot. The raw record and extra cycles remain unchanged. This is pilot evidence; no final diffusivity or heat-loss coefficient is inferred here.
