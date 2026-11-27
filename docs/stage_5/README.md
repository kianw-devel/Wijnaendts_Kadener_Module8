# Stage 5: production-record audit

Working Stage 4 criteria are unchanged: mean change ≤0.10 °C, amplitude change ≤5%, phase change ≤0.05 rad, signal amplitude/residual RMS ≥5. Require two consecutive passing comparisons, then five subsequent complete periods. Search checks T1 plus at least two fixed downstream sensors together; this is a minimum sensor-count screen, not final model-validity certification.

| Period (s) | Raw file | Complete cycles | Earliest confirmation cycle | Full cycles afterward | Five available? |
|---|---|---:|---:|---:|---|
| 300 | run_20261123_101037_601922_pi_kp20_ki0p5.csv | 6 | No pass | 0 | False |
| 400 | run_20261123_104402_548497_pi_kp20_ki0p5.csv | 5 | 3 | 2 | False |
| 500 | run_20261123_111746_699237_pi_kp20_ki0p5.csv | 4 | 3 | 1 | False |
| 500 | run_20261123_121220_359902_pi_kp20_ki0p5.csv | 5 | No pass | 0 | False |

The four files include restarts/stops and new phase origins. They cannot be silently concatenated as uninterrupted settled cycles. Exported/run-start metadata does not establish prior settling before each restart. Startup and all raw values remain unchanged. The first cycle is assessed, not relabeled settled simply to reach a count of five.

The 100/200 s Stage 4 pilots remain reusable candidates under their documented sensor-map and ambient limitations. For the 300/400/500 s files above, insufficient qualifying retained cycles must be reported as a protocol shortfall unless additional raw evidence is located. Existing files remain useful provisional measurements; no missing data are generated.

See [run audit](run_audit.csv), [per-cycle fits](cycle_fits.csv), and [individual settling checks](settling_checks.csv). SHA-256 hashes identify the audited raw inputs. Source files remain under `python/run_data/`. Sensor-map applicability, room-temperature drift and exact acquisition checkpoint still need confirmation before final production certification.

## Selected available intervals

At the user’s request, [the last five measured complete cycles](available_intervals/README.md) are now fitted at each period. They are provisional and retain the audit’s settling shortfalls; no simulated cycles replace measurements. Use these selections for subsequent analysis with explicit limitations.
