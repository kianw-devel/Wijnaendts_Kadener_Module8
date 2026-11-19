# 300 s PI: three repeatable cycles

## 300 s PI
Raw source: `run_20261118_103836_655964_pi_kp20_ki0p5.csv`. Kp=20, Ki=0.5, mean setpoint 40 °C, amplitude 14 °C. 4 complete cycles recorded.

| Cycle | Mean (°C) | Amplitude (°C) | Lag (°) |
|---|---:|---:|---:|
| 1 | 39.6287 | 14.1065 | 9.051 |
| 2 | 40.0064 | 14.2307 | 6.417 |
| 3 | 40.0002 | 14.2236 | 6.428 |
| 4 | 40.0032 | 14.2218 | 6.454 |

Cycles 2–4 are available, excluding startup. Combined mean 40.003 °C, amplitude 14.225 °C, phase lag 6.43°, RMS tracking error 1.131 °C. These approximately repeatable TEC cycles supersede the startup-inclusive interval for settled comparison. No additional 300 s PI acquisition is needed.

![Selected cycles](300s_cycles_2_to_4.png)
