# 300 s PI: first three complete cycles

**Kp=20, Ki=0.5, Ta=40 °C, Tb=14 °C.** Amplitude was reduced to retain the same 14 °C amplitude as the revised 200 s trial.

Selected Arduino time **56.067–956.067 s**, cycles **1–3**, as requested. Cycle 1 contains startup and is not relabeled as fully settled. Cycles 2–3 are approximately repeatable; no additional recording is required for this chosen initial comparison.

| Cycle | Mean TEC (°C) | Amplitude (°C) | Peak TEC (°C) |
|---|---:|---:|---:|
| 1 | 39.442 | 14.083 | 54.069 |
| 2 | 40.005 | 14.236 | 54.249 |
| 3 | 39.999 | 14.233 | 54.242 |

## Combined interval metrics

- Mean TEC: 39.816 °C; mean error (measured − requested): -0.179 °C.
- Fundamental amplitude: 14.176 °C; fitted/requested ratio: 1.0126.
- Phase lag: 7.37° (6.15 s).
- RMS tracking error: 1.791 °C.
- PWM range: -44 to 255; 0.67% at a limit. Cycle 1 includes a brief +255 command; cycles 2–3 do not saturate.

The fit uses constant + sine + cosine at the known period, with no drift removal. Startup affects the combined fit; use the separate cycle table when comparing repeatability. Arduino safety fields are OK throughout the selected interval.

![Tracking](tracking_fit.png)

![All six raw temperatures](history.png)

The 100 s result used Tb=16 °C, so the 100/300 s results are not a fixed-amplitude frequency comparison. Preserve both actual settings and do not substitute the requested 16 °C as this run’s amplitude.

[Raw recording](../../../../python/run_data/run_20261116_105553_476894_pi_kp20_ki0p5.csv). All 300 s attempts are listed in [attempt log](attempt_log.csv); prior cutoff attempts remain raw evidence. Exact inputs/events and hashes are preserved.

Future selection: use the earliest three complete cycles with approximately repeatable mean, amplitude and phase, retain startup in the full raw history, and stop acquiring once the needed interval is complete. Do not routinely wait for extra cycles. Numerical settling tolerances should be recorded before the next acquisition; this efficiency preference does not retroactively certify startup.
