# Stage 4: Pilot assessment and experiment plan

Existing 100/200 s PI records were assessed across TEC and T1–T5. Both use Ta=40 °C, Tb=14 °C, Kp=20 PWM/°C and Ki=0.5 PWM/(°C s). T1 is the measured rod boundary. Sensor positions use the [recorded map](../sensor_map/README.md); confirm the apparatus has not moved.

These historical runs are screening evidence, not automatically qualified Stage 4 pilots. Five complete periods must be retained **after** a numerical settling test passes at T1 and every retained rod sensor. Three repeatable TEC cycles alone do not meet that requirement.

## Proposed screening criterion for the next acquisition

Compare successive complete-cycle constant-plus-sine/cosine fits. At each retained rod sensor require mean change ≤0.10 °C, relative amplitude change ≤5%, and wrapped cycle-to-cycle phase change ≤0.05 rad for two consecutive comparisons. Require amplitude at least five times residual RMS as a conservative signal-quality screen, inspect residuals for drift/spikes/clipping, and retain five subsequent complete cycles while continuing the same checks. These are proposed practical tolerances, not instructor-prescribed values; tighten or revise them against measured noise and fit uncertainty before declaring a pass. Applying them to old data is retrospective.

CSV fit uncertainties are ordinary least-squares standard errors conditional on independent residuals. Thermal residuals are correlated and include drift/distortion, so these errors can be optimistic and are not total physical uncertainties. Cycle-to-cycle scatter and residual traces must also be considered. Phase is unwrapped spatially, with positive downstream lag.

### 100 s

5 complete cycles are present (5.05 total periods). Descriptive fit interval: 2880.816–3180.816 s. T5/T1 amplitude ratio = 0.150; T1→T5 lag = 1.907 rad.

| Rod sensor | Amplitude (°C) | Residual RMS (°C) | Lag from T1 (rad) |
|---|---:|---:|---:|
| T1 | 3.2399 | 0.0710 | 0.000 |
| T2 | 1.9501 | 0.0888 | 0.506 |
| T3 | 1.3520 | 3.8674 | -0.814 |
| T4 | 0.7600 | 0.1062 | 1.535 |
| T5 | 0.4870 | 0.1032 | 1.907 |

![All-sensor fits and residuals](100s_sensor_fits.png)

![Spatial pilot](100s_spatial_pilot.png)

### 200 s

4 complete cycles are present (4.70 total periods). Descriptive fit interval: 2069.363–2669.363 s. T5/T1 amplitude ratio = 0.233; T1→T5 lag = 1.290 rad.

| Rod sensor | Amplitude (°C) | Residual RMS (°C) | Lag from T1 (rad) |
|---|---:|---:|---:|
| T1 | 4.3820 | 0.0726 | 0.000 |
| T2 | 3.0306 | 0.0785 | 0.336 |
| T3 | 2.1315 | 0.0826 | 0.647 |
| T4 | 1.4722 | 0.0924 | 1.008 |
| T5 | 1.0209 | 0.1021 | 1.290 |

![All-sensor fits and residuals](200s_sensor_fits.png)

![Spatial pilot](200s_spatial_pilot.png)

## Findings before another run

The 100 s T3 trace has residual RMS 3.867 °C, exceeding its fitted amplitude 1.352 °C; it fails the signal-quality screen and needs a channel/contact check before reuse. T1, T2 and T4 have measurable oscillations; T5 is marginal under the proposed five-times-residual screen. At 200 s all five rod amplitudes exceed five times residual RMS. Existing files have only five total cycles at 100 s and four at 200 s, so neither contains five complete cycles after demonstrated rod settling. No raw values were removed or repaired.

## Next measurement plan

Use the existing fixed sensor map initially. Start PI at Ta=40 °C, Tb=14 °C, period=100 s, Kp=20, Ki=0.5. Record all six channels and the full startup. Once the rod-sensor criterion passes, retain five full additional periods (500 s); do not stop after five startup cycles. Then test 200 s at the same Ta/Tb and gains, preserving the transition and retaining five settled periods (1000 s) after the same test passes. Total duration is settling time plus these retained durations; no fixed settling time is assumed. Sample interval is approximately 0.84–0.86 s; verify it from the actual CSV.

Keep output limits/interlocks unchanged, T1 below 56 °C with margin, and period ≥100 s. Stop at any safety event. Use the same raw CSV through transitions where supported; record segment and settings. The GUI’s phase continuity during period changes must be verified before making that transition; no code change or phase-continuity guarantee is made by this analysis.

Use the pilot amplitudes and phases to choose at least three measurable rod sensors, aiming for far/first amplitude near 1/e and total lag roughly 0.5–2 rad where feasible. Do not move sensors solely to force a fit. If they move, remeasure positions and update the map before production. Save raw/event files, acquisition checkpoint, fit windows, cycle tests, per-sensor fits/residuals and spatial plots. Ambient remains the logged estimate; measure room temperature independently when possible.

## New 100 s pilot completed

[Five-cycle measured pilot, fits, uncertainties and spatial plots](pilot_100s/README.md): cycles 11–15 after the documented settling pass. Retain T1–T4 for the primary assessment; T5 remains exploratory because of one mean-change miss. The 200 s pilot is next. The Start/apply handler now preserves sine phase and PI integral during active settings changes, increments the segment and records a phase-continuous-change event. Eight offline mocked-serial tests pass, including a 100→200 s continuity check and existing safety/stop checks. Restart the GUI to load the change; a restart itself is a new acquisition and is not a phase-continuous transition.

## Completed pilot pair and production plan

- [100 s: cycles 11–15, 1047.060–1547.060 s](pilot_100s/README.md). Primary sensors T1–T4; T5 exploratory because of a borderline cycle-14 mean change.
- [200 s: cycles 10–14, 1918.035–2918.035 s](pilot_200s/README.md). All five rod channels pass the working cycle-change screens and have measurable oscillations.

Both pilots use mean 40 °C, amplitude 14 °C, PI Kp=20 PWM/°C and Ki=0.5 PWM/(°C s). At 100 s, T3/T1 amplitude ratio is 0.371 and lag is 0.969 rad, closely matching the planning targets. At 200 s, T4/T1 ratio is 0.339 and lag is 1.058 rad. Keep the measured layout unchanged; T1–T4 provide a common primary candidate set. Retain all raw channels and assess T5 separately rather than deleting it.

For production, begin with these tested settings and approximately 0.84–0.86 s acquisition. Apply the same working cycle-change and signal-quality criteria, then preserve five complete settled cycles at each selected period. Duration is measured settling time plus five periods; preserve all startup and transitions. Use T1 as boundary; keep all existing 56 °C host/rod limits and hardware protections. Confirm actual room temperature, sensor map and code checkpoint before production. The pilot pair was acquired in separate GUI sessions: it does not demonstrate a continuous 100→200 s transition. The revised GUI's phase continuity is verified offline; that restart departure is recorded here.

Saved files include byte-preserved raw snapshots and events, SHA-256 provenance, all-cycle settling checks, per-sensor mean/amplitude/phase and repeatability uncertainties, six-channel histories, residuals, and spatial pilot plots. These support A5 S18.9–S18.10 evidence; final material-parameter inference awaits production and validity checks.
