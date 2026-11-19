# Later-cycle audit

## 200 s PI
Raw source: `run_20261116_102445_811772_pi_kp20_ki0p5.csv`. Kp=20, Ki=0.5, mean setpoint 40 °C, amplitude 14 °C. 4 complete cycles recorded.

| Cycle | Mean (°C) | Amplitude (°C) | Lag (°) |
|---|---:|---:|---:|
| 1 | 39.8689 | 13.6241 | 7.276 |
| 2 | 39.9941 | 14.2093 | 9.717 |
| 3 | 39.9999 | 14.2165 | 9.680 |
| 4 | 39.9994 | 14.2151 | 9.647 |

Cycles 2–4 are available, excluding startup. Combined mean 39.998 °C, amplitude 14.214 °C, phase lag 9.68°, RMS tracking error 1.691 °C. These approximately repeatable TEC cycles supersede the startup-inclusive interval for settled comparison. No new 200 s PI acquisition is needed.

![Selected cycles](200s_cycles_2_to_4.png)

## 300 s PI
Raw source: `run_20261116_105553_476894_pi_kp20_ki0p5.csv`. Kp=20, Ki=0.5, mean setpoint 40 °C, amplitude 14 °C. 3 complete cycles recorded.

| Cycle | Mean (°C) | Amplitude (°C) | Lag (°) |
|---|---:|---:|---:|
| 1 | 39.4417 | 14.0829 | 10.127 |
| 2 | 40.0049 | 14.2358 | 6.028 |
| 3 | 39.9994 | 14.2330 | 6.013 |

Only cycles 2–3 remain after excluding startup. There is no complete fourth cycle in this file, so three post-startup cycles cannot be recovered.

## Remaining work

Stage 2: [the new 200 s raw-PWM result](../../stage_2/200s_repeatability/README.md) now supplies cycles 2–4; the historical drifting record remains archived.

Stage 3: the [new 300 s PI run](../period_300s/settled_results/README.md) supplies three repeatable post-startup cycles. Only the focused course-simulator same-Kp P/PI comparison remains outstanding in this audit.
