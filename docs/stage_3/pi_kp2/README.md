# S18.7: 100 s PI tuning: Kp=2

Selected Arduino interval **248.513–548.513 s**, cycles **2–4**. All selected safety fields are OK. The three cycle means are 40.451, 40.133, 40.038 °C. Amplitude is repeatable, but the cycle means retain a small drift; treat this as an approximately periodic comparison with remaining drift, not proof of exact stationarity. No prospective numerical settling tolerance was recorded.

Drive: Ta=40 °C, Tb=16 °C, period=100 s; room-temperature input 23.5 °C, χh=0.48724343 and χc=0.19566755 °C/PWM. PI with Kp=2 PWM/°C, Ki=0.08 PWM/(°C s), measured cooling multiplier r=2.4902 and conditional-integration anti-windup.

| Metric | Result |
|---|---:|
| mean_TEC_C | 40.2082 |
| mean_error_setpoint_minus_TEC_C | -0.2075 |
| amplitude_C | 4.9844 |
| amplitude_ratio | 0.3115 |
| phase_lag_rad | 1.5890 |
| phase_lag_s | 25.2904 |
| rms_tracking_error_C | 11.9136 |
| rms_sine_fit_residual_C | 0.1852 |
| median_sample_interval_s | 0.8550 |

Applied PWM limits and saturation are reported in tracking_metrics.csv. Fits use a common Arduino time axis and constant + sine + cosine at the known frequency, without removing drift. Positive lag means measured TEC follows the requested setpoint.

![History](history.png)

![Tracking and residuals](tracking_fit.png)

Integral action brings the mean close to 40 °C, but amplitude attenuation and phase lag remain. This Kp=2 tuning trial does not achieve the 16 °C amplitude objective; tuning remains necessary. T1 remains the measured rod boundary for later Angstrom fits; the TEC sensor is used here to assess actuator tracking.

The raw six-channel history, events, input hash, cycle check and metrics are saved. Earlier incomplete attempts remain unchanged. T3 has occasional abrupt disturbances in the history; no rod-wide settling claim is made.
