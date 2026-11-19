# Module 8 handoff: current work and next steps

Updated November 18, 2026. Repository: `/Users/benjaminnakash-kadener/Documents/GitHub/Wijnaendts_Kadener_Module8`.

## How to work with the user

Inspect the actual repository before making claims. Preserve all raw measurements unchanged. Never fabricate measurements, replace missing cycles with simulated data, or label startup as settled.

Give concise, step-by-step instructions. End each response with **You next:** for the user's physical action and **Me next:** for the assistant's code, analysis or documentation work. Do authorized analysis and file updates directly. The user operates hardware, power, Arduino uploads and the GUI. Explain what evidence must be saved as it comes up. Avoid duplicate reports and unnecessary repeat measurements.

When the user says “check now,” read the newest actual CSV and matching events, identify the active segment and settings, and compare complete cycles. Do not infer elapsed acquisition time from wall-clock time.

## Current stage

- Stages 2 and 3: summaries and analyses assembled; limitations are documented.
- Stage 4: completed 100 s and 200 s pilots, each with five retained post-settling cycles.
- **Current task: Stage 5 production measurements.**
- Required production periods: **100, 200, 300, 400 and 500 s**.
- Reuse the qualifying 100/200 s pilot intervals if the final sensor map and geometry remain unchanged.
- **300, 400 and 500 s still need qualifying production records.** The older Stage 3 300 s control record does not establish five settled rod-sensor cycles.

## Selected operating settings

| Setting | Value |
|---|---:|
| Controller | PI |
| Mean Ta | 40 °C |
| Amplitude Tb | 14 °C |
| Kp | 20 PWM counts/°C |
| Ki | 0.5 PWM counts/(°C s) |
| Period | Required production period |
| Acquisition interval | Approximately 0.84–0.86 s; verify actual CSV |

The original 16 °C amplitude caused temperature-limit stops in some trials. The reduction to 14 °C and matched feedforward/P/PI comparison are documented. Never silently report a 14 °C trial as meeting the original 16 °C target.

Keep existing limits and hardware protections active. The GUI uses a 56 °C limit, including the rod-base guard. Never bypass shutdowns. Record the actual ambient estimate and its method for each session; do not silently substitute historical ambient values.

## Sensor map and geometry

The embedded TEC/A0 sensor controls experimental feedback. It is separate from the rod boundary.

| Sensor | Pin | Position from T1 |
|---|---|---:|
| TEC | A0 | Separate TEC sensor |
| T1 | A1 | 0 cm |
| T2 | A2 | 2.75 cm |
| T3 | A3 | 5.00 cm |
| T4 | A4 | 8.00 cm |
| T5 | A5 | 10.75 cm |

Diameter: 12.7 mm. Analysis length T1→tip: 20.5 cm. [Sensor map and provisional uncertainties](../sensor_map/README.md).

**Measured T1 supplies the Angstrom boundary condition**, not the setpoint or embedded TEC temperature. Do not move sensors without recording the revised positions and associating a new map with later records.

## Acquisition software

- [Python GUI](../../python/module_08_rod_acquisition_gui.py)
- [Arduino sketch](../../arduino/module_08_rod_controller/module_08_rod_controller.ino)
- Raw CSV, command CSV and event JSONL: `python/run_data/`.

PI runs in Python; Arduino acquires six channels, applies commands and enforces independent interlocks.

The GUI was updated so applying settings to an **active waveform preserves sine phase and PI integral state**, increments the segment, and logs the settings change. A stopped/restarted run starts fresh. The running GUI must have been restarted after the update to load the fix. No Arduino upload was needed for that change.

Eight offline mocked-serial tests passed:

```bash
QT_QPA_PLATFORM=offscreen /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 -m unittest discover -s tests -p test_stage1.py
```

No physical phase-continuity test is claimed. The two completed Stage 4 pilots were acquired in separate GUI sessions; document that departure from the continuous-transition instruction.

## Working settling criteria

These were proposed by the previous assistant, **not supplied numerically by the teacher**. Compare successive complete-cycle sine fits at T1 and each retained rod sensor:

- Mean change ≤0.10 °C.
- Relative amplitude change ≤5%.
- Phase change ≤0.05 rad.
- Require two consecutive passing comparisons.
- Screen amplitude/residual RMS ≥5 and inspect residuals for drift, spikes and clipping.

After settling passes, retain **five subsequent complete cycles**, continuing to check quality. Five cycles since startup is not sufficient. At least three rod sensors must have measurable amplitude and phase. Keep every raw channel even if excluded from a primary spatial fit.

These practical tolerances still need defensible justification against measured noise, uncertainty and repeatability; do not present them as universal limits. Current error bars are sample SD across single-cycle fits: repeatability estimates, not total uncertainty. Position/contact/calibration error, ambient drift and correlated residuals remain relevant.

## Completed 100 s pilot

Raw file: `python/run_data/run_20261118_111709_981919_pi_kp20_ki0p5.csv`.

- Phase origin: 47.060 s.
- Consecutive settling passes ended at cycles 9 and 10.
- Retain cycles **11–15**, Arduino **1047.060–1547.060 s**.
- T1–T4 passed throughout the retained interval.
- T5 missed one mean-change check at cycle 14: 0.105 °C. Treat it as exploratory for this interval.
- The new T3 trace is clean; an older historical pilot had disturbances.

| Sensor | Amplitude (°C) | Lag from T1 (rad) |
|---|---:|---:|
| T1 | 5.931 | 0 |
| T2 | 3.638 | 0.472 |
| T3 | 2.202 | 0.969 |
| T4 | 1.316 | 1.547 |
| T5 | 0.828 | 1.896 |

[Report and saved artifacts](../stage_4/pilot_100s/README.md). Analysis: `python/analysis/finalize_stage4_100s.py`.

## Completed 200 s pilot

Raw file: `python/run_data/run_20261118_193459_711614_pi_kp20_ki0p5.csv`.

- Phase origin: 118.035 s.
- Consecutive settling passes ended at cycles 8 and 9.
- Retain cycles **10–14**, Arduino **1918.035–2918.035 s**.
- All five rod sensors passed the working checks throughout the retained interval.

| Sensor | Amplitude (°C) | Lag from T1 (rad) |
|---|---:|---:|
| T1 | 7.446 | 0 |
| T2 | 5.135 | 0.361 |
| T3 | 3.635 | 0.672 |
| T4 | 2.524 | 1.058 |
| T5 | 1.785 | 1.329 |

[Report and saved artifacts](../stage_4/pilot_200s/README.md). Analysis: `python/analysis/finalize_stage4_200s.py`.

[Overall Stage 4 assessment and plan](../stage_4/README.md). Both pilots have byte-preserved raw snapshots, events, provenance hashes, all-cycle tests, sensor metrics, histories, fitted traces, residuals and spatial plots. Extra cycles remain preserved. No final diffusivity or heat-loss inference has yet been completed from these pilots.

## Next actions: Stage 5

**Assistant first:** Inspect current files and register reusable 100/200 s intervals in a production manifest. Do not repeat them unnecessarily. Confirm metadata and map applicability; retain any unresolved ambient/position uncertainties.

**User next:** Acquire 300 s with PI, Ta=40 °C, Tb=14 °C, Kp=20, Ki=0.5. Keep geometry and map unchanged. Record ambient. If using an active updated GUI, change only period and apply settings to preserve phase. Otherwise document the restart/new run.

**Assistant next:** Check rod settling independently at 300 s. Once it passes, retain five complete settled cycles, check signal quality, save selected intervals and analysis. Repeat at 400 s and 500 s.

| Period | Five retained cycles, excluding settling |
|---|---:|
| 300 s | 25 min |
| 400 s | 33 min 20 s |
| 500 s | 41 min 40 s |

Do not promise a fixed settling time. Preserve startup, frequency changes, restarts, safety events and raw records. Prefer one continuous acquisition through active period changes where practical. Stage 5 ends only when all five required periods meet retained-cycle, metadata, settling and sensor requirements.

## Existing Stage 2 and Stage 3 work

- [Stage 2 summary](../stage_2/README.md).
- [Stage 3 summary](../stage_3/README.md).
- [Focused simulator comparison](../stage_3/focused_simulation/README.md).

Simulator originals were moved and renamed without changing contents:

```text
docs/stage_3/focused_simulation/raw/p_only_100s_kp8.csv
docs/stage_3/focused_simulation/raw/pi_100s_kp8_ki0p196.csv
```

They originated as `angstrom-coupled.csv` and `angstrom-coupled (1).csv`. Simulator settings: coupled model, diameter 12.7 mm, modeled span 205 mm, Ta40/Tb14/period100, Kp8 %/°C; PI Ki0.196 %/(°C s), D off. Simulator feedback uses rod T0; experiment uses embedded TEC. Default simulated sensor fractions differ from the actual sensor map. These are documented limitations, not identical apparatus configurations.

Older Stage 2/3 historical reports and scripts may retain outdated interval descriptions. Use the current main summaries and linked finalized intervals as the starting point, checking actual files. Raw data take precedence over prose and filenames.

## A5: evidence to preserve for later

Individual PDF; planned deadline November 23 at 9:05 AM, subject to Moodle confirmation. Approximately 4–6 main pages using existing lab evidence. No new measurements are introduced solely for A5.

Source: `docs/assessments/a5_angstrom_derivation_plan.md`.

Required supporting locations:

```text
docs/module_notes/module_08_angstrom.md
data/module_08/
docs/figures/module_08/
```

Maintain one S18.1–S18.10 evidence table with result, links and departures. These locations/table must be checked and populated as appropriate; this handoff does not assert they are already complete.

A5 covers:

1. Boundary-control evidence: raw PWM, feedforward, P, PI, tuning, actual safe amplitude and safety-limited departures.
2. Characteristic lengths from measured parameters and their physical meaning.
3. Spatial fits and diffusivity/heat-loss estimates with uncertainties at **all five production periods**.
4. Matched experiment/theory/numerical-model comparison and scientific conclusion.

Preserve exact raw sources, fit intervals, exclusions, intermediate fits, residuals, sensor map, settings and exact Git checkpoint. No final A5 completion claim is justified until production, later-stage analyses and checkpoint checks are finished. No PDF has been requested at this handoff stage.
