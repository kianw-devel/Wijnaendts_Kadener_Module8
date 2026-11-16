# 200 s PI: first three complete cycles

**Kp=20, Ki=0.5, Ta=40 °C, Tb=14 °C.** Amplitude was reduced after the 16 °C attempts reached the 56 °C host stop threshold.

Selected Arduino time **1869.363–2469.363 s**, cycles **1–3**, as requested. Cycle 1 contains startup and is not relabeled as fully settled. Cycles 2–3 are approximately repeatable; no additional recording is required for this chosen initial comparison.

| Cycle | Mean TEC (°C) | Amplitude (°C) | Peak TEC (°C) |
|---|---:|---:|---:|
| 1 | 39.869 | 13.624 | 53.275 |
| 2 | 39.994 | 14.209 | 54.222 |
| 3 | 40.000 | 14.216 | 54.238 |

## Combined interval metrics

- Mean TEC: 39.954 °C; mean error (measured − requested): -0.041 °C.
- Fundamental amplitude: 14.014 °C; fitted/requested ratio: 1.0010.
- Phase lag: 8.92° (4.95 s).
- RMS tracking error: 1.969 °C.
- PWM range: -255 to 111; 1.00% at a limit. Cycle 1 includes a brief −255 command; cycles 2–3 do not saturate.

The fit uses constant + sine + cosine at the known period, with no drift removal. Startup affects the combined fit; use the separate cycle table when comparing repeatability. Arduino safety fields are OK throughout the selected interval.

![Tracking](tracking_fit.png)

![All six raw temperatures](history.png)

The 100 s result used Tb=16 °C, so the 100/200 s results are not a fixed-amplitude frequency comparison. Preserve both actual settings and do not substitute the requested 16 °C as this run’s amplitude.

[Raw recording](../../../../python/run_data/run_20261116_102445_811772_pi_kp20_ki0p5.csv). All 200 s attempts are listed in [attempt log](attempt_log.csv); prior cutoff attempts remain raw evidence. Exact inputs/events and hashes are preserved.

Future selection: use the earliest three complete cycles with approximately repeatable mean, amplitude and phase, retain startup in the full raw history, and stop acquiring once the needed interval is complete. Do not routinely wait for extra cycles. Numerical settling tolerances should be recorded before the next acquisition; this efficiency preference does not retroactively certify startup.
