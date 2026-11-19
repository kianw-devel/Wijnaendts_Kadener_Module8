# 300 s raw-PWM repeatability check

Raw record: [CSV](../../../python/run_data/run_20261118_095616_582200_manual_kp1_ki0p08.csv).

Zero-centered raw PWM: ua = 0, ub = 50 PWM counts, period = 300 s. No feedback or heating/cooling compensation. Retain cycles 2–4, Arduino time 319.799–1219.799 s; exclude cycle 1 as startup. Raw data remain unchanged.

| Cycle | Fitted TEC mean (°C) | Fundamental amplitude (°C) | Phase lag relative to waveform origin (°) |
|---|---:|---:|---:|
| 2 | 28.3304 | 8.6025 | 51.1454 |
| 3 | 28.2915 | 8.6841 | 50.6443 |
| 4 | 28.1895 | 8.6279 | 50.7311 |

Fits use a constant plus sine and cosine at the 300 s drive period. Across these three cycles, mean spread is 0.141 °C, amplitude spread is 0.082 °C (about 0.9%), and phase spread is 0.501°. These are approximately repeatable cycles, with a small remaining downward mean drift; they are not perfectly stationary. All recorded active-run Arduino safety statuses were OK. Room temperature is logged as 22 °C; its independent measurement has not been verified here.

## Combined results

Mean TEC: **28.271 °C**; amplitude: **8.638 °C**; lag relative to applied PWM: **49.83°** (41.52 s); residual RMS: **0.761 °C**; residual amplitude: **1.183 °C**. Mean minus logged 22 °C room reference: **6.271 °C**. The logged room reference remains unverified.

![Measured fit, PWM, and residual](300s_fit.png)

![Six-channel active history](six_channel_history.png)
