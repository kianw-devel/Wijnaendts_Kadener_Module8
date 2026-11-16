# S18.7: Initial 100 s PI result

Selected Arduino interval **752.657–1052.657 s**, cycles **3–5**. All selected safety fields are OK. The three cycle means are 40.027, 39.925, 40.050 °C. Amplitude is repeatable, but the cycle means retain a small drift; treat this as an approximately periodic comparison with remaining drift, not proof of exact stationarity. No prospective numerical settling tolerance was recorded.

Drive: Ta=40 °C, Tb=16 °C, period=100 s; room-temperature input 23.5 °C, χh=0.48724343 and χc=0.19566755 °C/PWM. PI with Kp=1 PWM/°C, Ki=0.08 PWM/(°C s), measured cooling multiplier r=2.4902 and conditional-integration anti-windup.

| Metric | Result |
|---|---:|
| mean_TEC_C | 39.9947 |
| mean_error_setpoint_minus_TEC_C | -0.0024 |
| amplitude_C | 3.5519 |
| amplitude_ratio | 0.2220 |
| phase_lag_rad | 2.0440 |
| phase_lag_s | 32.5308 |
| rms_tracking_error_C | 12.6704 |
| rms_sine_fit_residual_C | 0.1257 |
| median_sample_interval_s | 0.8550 |

Applied PWM limits and saturation are reported in tracking_metrics.csv. Fits use a common Arduino time axis and constant + sine + cosine at the known frequency, without removing drift. Positive lag means measured TEC follows the requested setpoint.

![History](history.png)

![Tracking and residuals](tracking_fit.png)

Integral action brings the mean close to 40 °C, but amplitude attenuation and phase lag remain. This initial same-Kp comparison does not achieve the 16 °C amplitude objective; tuning remains necessary. T1 remains the measured rod boundary for later Angstrom fits; the TEC sensor is used here to assess actuator tracking.

The raw six-channel history, events, input hash, cycle check and metrics are saved. Earlier incomplete attempts remain unchanged. T3 has occasional abrupt disturbances in the history; no rod-wide settling claim is made.
