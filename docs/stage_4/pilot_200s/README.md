# S18.10: 200 s measured pilot

PI: Ta=40 °C, Tb=14 °C, Kp=20 PWM/°C, Ki=0.5 PWM/(°C s). Fit cycles **10–14**, Arduino **1918.035–2918.035 s**, after consecutive settling comparisons 8 and 9. Additional cycles remain in the snapshot; they were not used to select a prettier fit.

Working criteria: successive-cycle mean change ≤0.10 °C, amplitude change ≤5%, phase change ≤0.05 rad for two consecutive comparisons, with amplitude/residual-RMS ≥5 and residual inspection. These practical criteria were proposed before this run but are not instructor-specified. All five rod sensors meet the cycle-change tests throughout cycles 10–14 and have clear measured oscillations.

| Sensor | Mean (°C) | Amplitude (°C) | Cycle amplitude SD (°C) | Lag from T1 (rad) | Residual RMS (°C) |
|---|---:|---:|---:|---:|---:|
| T1 | 37.465 | 7.446 | 0.009 | 0.000 | 0.038 |
| T2 | 35.879 | 5.135 | 0.017 | 0.361 | 0.036 |
| T3 | 35.026 | 3.635 | 0.016 | 0.672 | 0.032 |
| T4 | 34.093 | 2.524 | 0.020 | 1.058 | 0.036 |
| T5 | 33.430 | 1.785 | 0.011 | 1.329 | 0.031 |

Error bars show sample SD across five single-cycle fits, not total uncertainty or independent-sample standard error. They represent observed repeatability; systematic calibration/contact errors, ambient drift, correlated residuals and position errors remain. Full cycle means/phases and residuals are saved to test the chosen tolerances against observed variation rather than treating 0.10 °C as a universal physical limit.

![History](history.png)

![Per-sensor fits and residuals](sensor_fits.png)

![Spatial amplitudes and phases](spatial_pilot.png)

For T1–T4, B4/B1=0.339 and lag=1.058 rad. Compare with planning targets 1/e≈0.368 and 0.5–2 rad; these are planning targets, not fit constraints. T1–T3 alone may provide a more balanced primary span. Both pilots now support keeping the existing positions; use T1–T4 as a common primary sensor set and examine T5 separately.

T3 is clean in this retained interval. The raw record and extra cycles remain unchanged. This is pilot evidence; no final diffusivity or heat-loss coefficient is inferred here.
