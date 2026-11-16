# S18.6: 100 s feedforward result

Selected Arduino interval **446.182–746.182 s**, cycles **5–7**. All selected safety fields are OK. The three cycle means are 40.690, 40.783, 40.845 °C. Amplitude is repeatable, but the mean still rises by 0.155 °C across these cycles; treat this as an approximately periodic comparison with remaining drift, not proof of exact stationarity. No prospective numerical settling tolerance was recorded.

Drive: Ta=40 °C, Tb=16 °C, period=100 s; room-temperature input 23.5 °C, χh=0.48724343 and χc=0.19566755 °C/PWM. Static feedforward only; Kp and Ki fields are inactive in this mode.

| Metric | Result |
|---|---:|
| mean_TEC_C | 40.7674 |
| mean_error_setpoint_minus_TEC_C | -0.7793 |
| amplitude_C | 3.9829 |
| amplitude_ratio | 0.2489 |
| phase_lag_rad | 1.3416 |
| phase_lag_s | 21.3520 |
| rms_tracking_error_C | 11.0654 |
| rms_sine_fit_residual_C | 0.0746 |
| median_sample_interval_s | 0.8590 |

Applied PWM: 1–67; no ±255 saturation. Fits use a common Arduino time axis and constant + sine + cosine at the known frequency, without removing drift. Positive lag means measured TEC follows the requested setpoint.

![History](history.png)

![Tracking and residuals](tracking_fit.png)

Static feedforward produces a mean near 40 °C but only about one quarter of the requested oscillation amplitude and substantial phase lag. It does not compensate thermal dynamics. T1 remains the measured rod boundary for later Angstrom fits; the TEC sensor is used here to assess actuator tracking.

The raw six-channel history, events, input hash, cycle check and metrics are saved. Earlier incomplete attempts remain unchanged. T3 has occasional abrupt disturbances in the history; no rod-wide settling claim is made.
