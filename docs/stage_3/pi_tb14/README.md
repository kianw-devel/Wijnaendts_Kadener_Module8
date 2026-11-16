# S18.7: 100 s PI result

Selected Arduino interval **2780.816–3080.816 s**, cycles **2–4**. All selected safety fields are OK. The three cycle means are 39.921, 40.004, 40.008 °C. Amplitude is repeatable, but cycle means retain a small drift; treat this as an approximately periodic comparison with remaining drift, not proof of exact stationarity. No prospective numerical settling tolerance was recorded.

Drive: Ta=40 °C, Tb=14 °C, period=100 s; room-temperature input 23.5 °C, χh=0.48724343 and χc=0.19566755 °C/PWM. PI with Kp=20 PWM/°C and cooling multiplier r=2.4902. Ki=0.5 PWM/(°C s), with conditional-integration anti-windup.

| Metric | Result |
|---|---:|
| mean_TEC_C | 39.9681 |
| mean_error_setpoint_minus_TEC_C | 0.0267 |
| amplitude_C | 13.8967 |
| amplitude_ratio | 0.9927 |
| phase_lag_rad | 0.3378 |
| phase_lag_s | 5.3756 |
| rms_tracking_error_C | 3.3137 |
| rms_sine_fit_residual_C | 0.0682 |
| median_sample_interval_s | 0.8610 |

Applied PWM limits and saturation are reported in tracking_metrics.csv. Fits use a common Arduino time axis and constant + sine + cosine at the known frequency, without removing drift. Positive lag means measured TEC follows the requested setpoint.

![History](history.png)

![Tracking and residuals](tracking_fit.png)

PI at Kp=20 and Ki=0.5 brings the mean and amplitude close to their requested values. Compare against P-only at the same Kp and drive settings to assess integral action. T1 remains the measured rod boundary for later Angstrom fits; the TEC sensor is used here to assess actuator tracking.

The raw six-channel history, events, input hash, cycle check and metrics are saved. Earlier incomplete attempts remain unchanged. T3 has occasional abrupt disturbances in the history; no rod-wide settling claim is made.
