# Saved 200 s coupled simulation

Original `angstrom-coupled.csv` renamed to [pi_200s_kp7p843_ki0p19608.csv](raw/pi_200s_kp7p843_ki0p19608.csv) without changing its bytes. Metadata, hash and selection: [provenance](simulation_provenance.json).

Export covers 562.158–2565.588 s. Last five complete fixed-time windows: 1400–2400 s. These are selected for inspection, not automatically certified by elapsed time.

![Simulation](simulation_200s.png)

| Channel | Mean (°C) | Amplitude (°C) | Lag relative to setpoint (°) |
|---|---:|---:|---:|
| setpoint_C | 40.000 | 14.000 | 0.00 |
| TEC_C | 40.622 | 15.544 | -3.04 |
| T0_C | 40.000 | 13.108 | 8.79 |
| T1_C | 38.751 | 9.019 | 29.18 |
| T2_C | 37.374 | 5.443 | 56.22 |
| T3_C | 36.080 | 2.818 | 91.08 |
| T4_C | 35.100 | 1.372 | 141.89 |
| T5_C | 34.711 | 1.137 | 179.60 |

## Repeatability

[Cycle checks](simulation_cycle_checks.csv) apply the previously documented working thresholds: successive-cycle mean change ≤0.1 °C, amplitude change ≤5%, phase change ≤0.05 rad. They are analysis choices, not instructor-mandated values. Fixed windows share the same drive phase even if their edges do not coincide with setpoint zero crossings. Export metadata record settings at export only; they cannot prove all historical settings stayed fixed.

- T0_C: 5/5 selected windows pass the preceding-cycle comparison.
- T1_C: 5/5 selected windows pass the preceding-cycle comparison.
- T2_C: 5/5 selected windows pass the preceding-cycle comparison.
- T3_C: 5/5 selected windows pass the preceding-cycle comparison.
- T4_C: 5/5 selected windows pass the preceding-cycle comparison.
- T5_C: 5/5 selected windows pass the preceding-cycle comparison.

## Matching limitations

Export settings match period 200 s, mean 40 °C, amplitude 14 °C, PI Kp=7.843 %/°C and Ki=0.19608 %/(°C s), D off. Ambient is 22 °C, versus the assumed 23.5 °C analytical ambient. Simulator feedback is rod T0; experimental feedback is embedded TEC.

Simulator coordinates are 0, 24.6, 57.4, 98.4, 147.6 and 194.75 mm. Experimental rod coordinates are 0, 27.5, 50, 80 and 107.5 mm. Only the origin coincides. Exported values at neighboring coordinates must not be relabeled as measurements at matching positions. Interpolation across these widely spaced nodes has unresolved spatial error. A strict matched-position integrated comparison therefore remains incomplete.

Next: check whether simulator sensor positions can be edited. If supported, retain T0 at 0 and set at least two downstream positions to measured coordinates (27.5, 50 or 80 mm), then export a new same-period run. Preserve this export as evidence of the existing configuration. If coordinates are fixed, document a coarse-position comparison or obtain a model output at the actual measured coordinates before claiming the required match.
