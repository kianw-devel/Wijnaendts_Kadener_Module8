# Stage 5: Production data

## Reuse of Stage 4 pilots

Stage 5 permits reuse of pilot records with the final production geometry and sensor map, the selected operating settings, complete metadata, at least five complete settled cycles, and measurable amplitude and phase at three or more rod sensors. See the [lab instructions](https://sethfraden.github.io/Phys39F26-course/labs/lab-09/) and [Stage 4 assessment](../stage_4/README.md).

The two CSVs below are complete copies of the Stage 4 raw snapshots, including startup and additional cycles. No rows or values were removed or corrected. Select the documented settled intervals in analysis code; do not treat the entire acquisition as settled production data.

| Period | Production copy | Selected Arduino-time interval (s) | Complete retained cycles | Qualified rod sensors |
|---|---|---|---|---|
| 100 s | [reused_100s_raw.csv](reused_100s_raw.csv) | 1047.060–1547.060 | 11–15 (500 s) | T1–T4; T5 exploratory |
| 200 s | [reused_200s_raw.csv](reused_200s_raw.csv) | 1918.035–2918.035 | 10–14 (1000 s) | T1–T5 |

The CSV time column is `time_ms`; divide by 1000 to obtain the Arduino seconds above. Each record has its own time origin and was acquired in a separate GUI session. These records do not demonstrate a continuous 100→200 s transition.

## Settings and qualification evidence

Both selected intervals use PI control with mean setpoint Ta = 40 °C, sinusoidal amplitude Tb = 14 °C, Kp = 20 PWM/°C, and Ki = 0.5 PWM/(°C s). The user confirmed the shared operating settings. The selected intervals contain all six temperature channels and no flagged safety events. T1 is the measured rod boundary; TEC is a separate actuator sensor.

The existing pilot analysis compares successive complete-cycle constant-plus-sine/cosine fits. Its working settling criteria are mean change ≤0.10 °C, relative amplitude change ≤5%, and wrapped phase change ≤0.05 rad for two consecutive comparisons. Five subsequent complete cycles are retained while continuing those checks. Signal quality requires amplitude/residual RMS ≥5, together with residual inspection for drift, spikes, and clipping. These are practical pilot-defined tolerances, not instructor-prescribed thresholds.

- **100 s:** Settling comparisons 9 and 10 precede retained cycles 11–15. T1–T4 pass the documented cycle-change checks throughout the retained interval and have measurable oscillations. T5 has a cycle-14 mean change of 0.105 °C, exceeding the 0.10 °C threshold; keep its raw data but treat it as exploratory. See the [pilot report](../stage_4/pilot_100s/README.md), [settling checks](../stage_4/pilot_100s/settling_checks.csv), and [sensor metrics](../stage_4/pilot_100s/sensor_metrics.csv).
- **200 s:** Settling comparisons 8 and 9 precede retained cycles 10–14. All five rod sensors pass the documented cycle-change checks throughout the retained interval and have measurable oscillations. See the [pilot report](../stage_4/pilot_200s/README.md), [settling checks](../stage_4/pilot_200s/settling_checks.csv), and [sensor metrics](../stage_4/pilot_200s/sensor_metrics.csv).

This reuse relies on the saved Stage 4 analysis; copying the files does not constitute a new fit or settling analysis. T1–T4 provide a common primary candidate set across the two periods.

## Sources, metadata, and provenance

| Period | Original acquisition | Stage 4 snapshot | Supporting records |
|---|---|---|---|
| 100 s | `run_20261118_111709_981919_pi_kp20_ki0p5.csv` | [raw.csv](../stage_4/pilot_100s/input_ed14209b6d3d/raw.csv) | [Events and acquisition metadata](../stage_4/pilot_100s/input_ed14209b6d3d/events.jsonl), [provenance](../stage_4/pilot_100s/provenance.json) |
| 200 s | `run_20261118_193459_711614_pi_kp20_ki0p5.csv` | [raw.csv](../stage_4/pilot_200s/input_d8d7971a2bc8/raw.csv) | [Events and acquisition metadata](../stage_4/pilot_200s/input_d8d7971a2bc8/events.jsonl), [provenance](../stage_4/pilot_200s/provenance.json) |

SHA-256 hashes of the Stage 5 copies, matching the current Stage 4 snapshots byte for byte:

```text
936dd1af4cb3e4e4ed7f618d8fa649cb4be04e217ae3af49fe1222eba0a6ab30  reused_100s_raw.csv
c884e23e6036be86f0560200385807dada7f95ce22802febc9d6fa24d7e3e440  reused_200s_raw.csv
```

The older hashes in the Stage 4 provenance files correspond to CRLF line endings. Restoring CRLF line endings in memory reproduces those hashes for both snapshots; the current LF copies have matching data content but different byte-level hashes. The Stage 5 copies preserve the current source bytes without line-ending conversion.

## Configuration and remaining checks

Reuse is conditional on confirming that the final production apparatus matches the [recorded sensor map and rod geometry](../sensor_map/README.md). This physical confirmation has not yet been explicitly recorded in this document. The map places T1–T5 at 0, 2.75, 5.00, 8.00, and 10.75 cm from T1. Preserve the map's position-uncertainty qualifications and complete its outstanding photo/diagram documentation. If sensors move, the earlier map applies only to the earlier records; reassess reuse against the final production configuration.

The event logs contain ambient temperature 22.5 °C, described in Stage 4 as a logged estimate rather than a verified independent room-temperature measurement. Preserve that limitation; a measurement made today cannot establish historical room temperature or drift.

Before declaring these entries fully qualified for Stage 5, confirm the physical configuration and review metadata completeness against the lab requirements. Keep the linked event records and acquisition code hashes with the dataset. Record new room-temperature measurements, restarts, frequency transitions, safety events, and protocol departures during subsequent acquisition.

## Production coverage

- **100 s and 200 s:** Copied reuse candidates with documented five-cycle settled intervals; final configuration/metadata checks remain as stated above.
- **300 s, 400 s, and 500 s:** Production records still to be acquired or identified and qualified separately.

Stage 5 is complete when all five periods have verified qualifying records, with raw data, metadata, event records, sensor map, and selected settled intervals available for the P4 data-readiness check. Apply any corrections or exclusions in analysis code while preserving these raw copies.
