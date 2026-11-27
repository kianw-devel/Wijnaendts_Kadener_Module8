# Integrated comparison with interpolated simulation

Reproduce: `python3 python/analysis/integrate_interpolated_simulation.py`.

Period 200 s, requested mean 40 °C and amplitude 14 °C. Measurements use Arduino time 1918.035–2918.035 s; simulation uses 1400–2400 s. Both sources remain unchanged. [Exact provenance](integrated_provenance.json) records hashes and phase alignment. Plotted measured/simulation traces use the last three complete setpoint-phase cycles contained in those intervals; metrics use the full five-cycle selections.

![Integrated comparison](integrated_comparison.png)

## Coordinate mapping and sensitivity

Simulation T0 corresponds to experimental rod T1 at x=0, not the experimental embedded TEC sensor. Every downstream simulation trace is explicitly interpolated between the exported bracketing sensor coordinates at each time sample; no extrapolation is used. [Mapping and weights](position_mapping.csv) preserve this operation. These are interpolated model outputs, not actual simulator nodes or measured data.

The alternate method interpolates log fundamental amplitude and unwrapped phase, then reconstructs a sinusoid using the same linearly interpolated mean. The shaded spread compares fundamental reconstructions from the two methods. It is a method-sensitivity illustration, not a confidence interval or guaranteed interpolation-error bound; both methods can share bias. Raw simulated distortion is shown by the solid orange trace and is not included in that spread.

| Position | Mean measured / simulation (°C) | Amplitude measured / simulation (°C) | Lag measured / simulation (°) | Max interpolation-method difference (°C) |
|---|---:|---:|---:|---:|
| T1, 0 mm | 37.465 / 40.000 | 7.446 / 13.108 | 35.77 / 8.79 | 0.000 |
| T2, 27.5 mm | 35.879 / 38.630 | 5.135 / 8.653 | 56.47 / 30.63 | 0.145 |
| T3, 50 mm | 35.026 / 37.685 | 3.635 / 6.098 | 74.27 / 47.50 | 0.279 |
| T4, 80 mm | 34.093 / 36.661 | 2.524 / 3.822 | 96.41 / 69.66 | 0.385 |
| T5, 107.5 mm | 33.430 / 35.898 | 1.785 / 2.465 | 111.91 / 95.66 | 0.207 |

## Agreement and discrepancy

All three descriptions reproduce decreasing oscillation amplitude and increasing downstream delay. The coupled simulation has a substantially different rod-boundary amplitude and mean from the measured boundary. Because alignment uses requested-setpoint phase, this control/boundary mismatch remains visible; no independent rod-boundary phase adjustment is made. Its downstream mismatch therefore cannot be attributed solely to rod diffusivity.

The analytical model uses measured T1 as its boundary, so its T1 agreement is imposed. Its q, q′ and mean-profile m were fitted to T1–T4 in this same experimental interval: that overlay is a consistency check. T5 is an extrapolation beyond the parameter-fit sensor array within the same dataset. The numerical simulation has not been retuned to these downstream traces. Its controller feeds back rod T0, unlike the experiment’s embedded TEC sensor; matching converted gains does not make those loops equivalent.

Ambient is 22 °C in the simulation versus assumed 23.5 °C in the analytical fit; that assumption is not a contemporaneous independent room measurement. Simulator thermal/TEC parameters are its model defaults unless recorded otherwise; do not call them measured apparatus parameters. Position interpolation, contact, sensor lag, heat-loss assumptions and uncertain physical parameters limit quantitative interpretation. A difference that persists after boundary differences are accounted for may indicate rod-model error, but this comparison alone cannot isolate its cause.

## Saved evidence and limits

[Metrics](interpolated_comparison_metrics.csv), [interpolated simulation samples](interpolated_simulation_samples.csv), and [aligned fundamental reconstructions](aligned_fundamental_histories.csv) are derived outputs with explicit labels. Raw measurements and the raw simulation export are preserved. This is a same-period, approximately matched-position comparison with documented interpolation, not an exact matched-node simulation. The original Stage 6 requirement for matched positions is addressed approximately; instructor acceptance of that approximation is not assumed. A model export at actual positions would best remove this ambiguity without new physical measurements.

