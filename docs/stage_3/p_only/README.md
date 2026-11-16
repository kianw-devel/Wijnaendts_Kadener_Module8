# S18.7: Initial 100 s P-only result

Selected Arduino interval **155.332–455.332 s**, cycles **2–4**. All selected safety fields are OK. The three cycle means are 30.365, 30.293, 30.171 °C. Amplitude is repeatable, but the cycle means retain a small drift; treat this as an approximately periodic comparison with remaining drift, not proof of exact stationarity. No prospective numerical settling tolerance was recorded.

Drive: Ta=40 °C, Tb=16 °C, period=100 s; room-temperature input 23.5 °C, χh=0.48724343 and χc=0.19566755 °C/PWM. P-only with Kp=1 PWM/°C and measured cooling multiplier r=2.4902. Integral action is inactive.

| Metric | Result |
|---|---:|
| mean_TEC_C | 30.2749 |
| mean_error_setpoint_minus_TEC_C | 9.7555 |
| amplitude_C | 1.8891 |
| amplitude_ratio | 0.1182 |
| phase_lag_rad | 1.1955 |
| phase_lag_s | 19.0277 |
| rms_tracking_error_C | 14.6202 |
| rms_sine_fit_residual_C | 0.0880 |
| median_sample_interval_s | 0.8590 |

Applied PWM: −15 to +25; no ±255 saturation. Fits use a common Arduino time axis and constant + sine + cosine at the known frequency, without removing drift. Positive lag means measured TEC follows the requested setpoint.

![History](history.png)

![Tracking and residuals](tracking_fit.png)

This low-gain P-only trial leaves substantial mean error and amplitude attenuation. Preserve it as the initial comparison before adding integral action at the same Kp. T1 remains the measured rod boundary for later Angstrom fits; the TEC sensor is used here to assess actuator tracking.

The raw six-channel history, events, input hash, cycle check and metrics are saved. Earlier incomplete attempts remain unchanged. T3 has occasional abrupt disturbances in the history; no rod-wide settling claim is made.
