# Focused 100 s P/PI simulation comparison

Coupled TEC–rod simulator; aluminum, diameter 12.7 mm, modeled length 205 mm, ambient 22 °C. Both runs request mean 40 °C, amplitude 14 °C and period 100 s. P gain stays at 8 %/°C; PI adds Ki=0.196 %/(°C s). D is disabled.

| Mode | Signal | Mean error (°C) | Amplitude ratio | Phase lag (°) | RMS tracking error (°C) |
|---|---|---:|---:|---:|---:|
| P only | T0_C | -2.350 | 0.834 | 10.16 | 3.286 |
| P only | TEC_C | -1.444 | 1.068 | -8.26 | 2.177 |
| PI | T0_C | 0.020 | 0.903 | 12.49 | 2.263 |
| PI | TEC_C | 0.785 | 1.153 | -5.90 | 2.033 |

![Comparison](comparison.png)

Selections use the last three complete 100 s cycles in each export: P-only 100–400 s; PI 300–600 s. These are approximate periodic intervals; slow drift and export-only settings metadata limit certification that every parameter stayed unchanged throughout the record.

The simulator feeds back rod sensor T0, whereas the physical GUI feeds back the separate TEC sensor. T0 tracking is therefore the primary simulated control comparison; TEC results are also reported to expose the sensor difference. Simulator rod sensor fractions are the exported defaults, not the experimental sensor coordinates. The 205 mm modeled span is an approximation to the measured first-hole-to-tip length.

Output conversion: 1% = 2.55 PWM counts. Thus Kp=8 corresponds to 20.4 PWM/°C and Ki=0.196 corresponds to 0.4998 PWM/(°C s), close to the experiment’s 20 and 0.5. Same gains do not make the different feedback configurations equivalent.

Raw exports: [P only](raw/p_only_100s_kp8.csv), [PI](raw/pi_100s_kp8_ki0p196.csv). They were renamed/moved without altering their contents. [Metrics](metrics.csv) and [metadata/hashes](provenance.json).

Integral action reduces T0 mean error from −2.350 to +0.020 °C, increases amplitude ratio from 0.834 to 0.903, and reduces RMS tracking error from 3.286 to 2.263 °C. Phase lag increases from 10.16° to 12.49°: integral action improves mean and amplitude tracking here but does not improve phase. Neither selected interval saturates. Using the previously reported retrospective tolerances (mean error ≤1 °C, amplitude error ≤10%, lag ≤20°), PI meets all three, while P-only misses mean and amplitude. These thresholds were not declared before acquisition. The physical 100 s experiment similarly showed improved mean/amplitude with PI but no lag improvement.
