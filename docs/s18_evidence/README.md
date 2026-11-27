# S18 evidence table

This table records the available evidence and departures, including checks reported by the team but not independently preserved as test records. Raw measurements remain unchanged. Analysis code checkpoint is pending review and commit.

| Step | Main result and evidence | Departure or limit |
|---|---|---|
| S18.1 | [Sensor map](../sensor_map/README.md); [baseline](../stage_1/README.md): six temperatures average 23.52 °C, spread 0.67 °C | Apparatus baseline is an ambient estimate, not independent room-air thermometry or a multi-temperature bath check; geometry bounds provisional |
| S18.2 | [Acquisition results](../stage_1/README.md), [GUI](../../python/module_08_rod_acquisition_gui.py), [Arduino](../../arduino/module_08_rod_controller/module_08_rod_controller.ino); team reported live display/CSV agreement and zero-output stop/restart | Not every channel/safety test has a separately archived verification record; do not infer all cutoffs were exercised |
| S18.3 | [Raw-PWM results](../stage_2/README.md), [200 s](../stage_2/200s_repeatability/README.md), [300 s](../stage_2/300s_repeatability/README.md), [numerical checks](../stage_2/six_case_simulation/README.md) | Historical 500 s trial precedes revised 300 s protocol; selected 100/200/300 s records have different ambient documentation and incomplete all-rod settling |
| S18.4 | [Experimental/simulated comparison](../stage_2/updated_comparison/README.md): positive-only 100 s uses ua=30, ub=10; zero-centered uses ua=0, ub=50 | Lower amplitude followed a safety stop; mean-temperature and amplitude differences confound a polarity-only interpretation |
| S18.5 | [Feedforward construction](../stage_3/README.md): measured slopes 0.48724343 and 0.19566755 °C/PWM, ratio 2.49016; actual comparison target 40±14 °C | Original ±16 °C target reduced for safety; historical slopes are not an in-situ dynamic calibration |
| S18.6 | [100 s comparison](../stage_3/comparison_tb14/README.md): feedforward interval 1468.755–1768.755 s; mean 38.565 °C, amplitude 3.482 °C | Three approximately periodic cycles; small mean drift remains |
| S18.7 | [Trial log and selected gains](../stage_3/README.md), [focused simulation](../stage_3/focused_simulation/README.md): selected Kp=20, Ki=0.5 at 100/200/300 s | Failed and initial trials retained; original ±16 °C safety limits and retrospective tolerances disclosed |
| S18.8 | [Common-setting comparison](../stage_3/comparison_tb14/tracking_comparison.csv): PI corrects mean/amplitude, not phase; [summary](../stage_3/README.md) | Common comparison is 40±14 °C; criteria chosen retrospectively; three-cycle selections are not strict all-channel settling certification |
| S18.9 | [100 s pilot](../stage_4/pilot_100s/README.md): retained 1047.060–1547.060 s, cycles 11–15; T1–T4 used | T5 fails the chosen mean-change criterion and is excluded from primary spatial regressions |
| S18.10 | [200 s pilot](../stage_4/pilot_200s/README.md): retained 1918.035–2918.035 s, cycles 10–14; all five rod sensors qualify | Thresholds are analysis choices, not instructor-imposed constants; ambient and systematic uncertainties remain |

[Production selection](../stage_5/available_intervals/README.md) and [Stage 6 audit](../stage_6/README.md) extend this evidence. The 300–500 s production intervals contain five measured cycles but lack demonstrated five-post-settling-cycle acceptance.
