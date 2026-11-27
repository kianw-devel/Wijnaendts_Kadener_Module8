# Analytical histories and experiment comparison

Reproduce: `python3 python/analysis/compare_theoretical_histories.py`.

Use the **200 s qualified pilot**, cycles 10–14, Arduino time 1918.035–2918.035 s, from `python/run_data/run_20261118_193459_711614_pi_kp20_ki0p5.csv`. The default 300 s record did not establish the required post-settling interval. Its replacement by the qualified 200 s pilot avoids calling provisional data settled. Source hash and parameters: [provenance](provenance.json).

## Model and boundary

At each measured position, use the finite insulated-tip mean and complex oscillation:

$$\overline T(x)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)},$$

$$T(x,t)=\overline T(x)+\operatorname{Re}\left\{C_0\frac{\cosh[s(L-x)]}{\cosh(sL)}e^{i\omega(t-t_0)}\right\},\qquad s=q+iq^\prime.$$

Measured T1 supplies a₀ and C₀. Use the fitted T1 phase on the original Arduino time axis; do not shift individual downstream traces to improve agreement. The derivative vanishes at the insulated tip. Finite-tip oscillations are used for all five positions consistently, including T5 beyond the retained T1–T4 parameter-fit array.

Parameters: m=5.1782 m⁻¹ from the independent finite-mean fit; q=13.6510 m⁻¹ and q′=13.2708 m⁻¹ from oscillatory spatial fits; L=0.205 m. Ambient 23.5 °C remains an assumption. These independently fitted mean and oscillatory parameters do not satisfy one shared m²=q²−q′² exactly. Keeping them separate exposes that mismatch; this is an empirical two-part reconstruction, not validation of one fully consistent parameter pair.

![Theoretical histories](theoretical_histories.png)

![Measurements and predictions](experiment_theory_overlay.png)

## Quantitative comparison

| Sensor | Mean measured / predicted (°C) | Amplitude measured / predicted (°C) | Lag measured / predicted (s) | RMS residual (°C) |
|---|---:|---:|---:|---:|
| T1 | 37.465 / 37.465 | 7.446 / 7.446 | 0.00 / -0.00 | 0.038 |
| T2 | 35.879 / 36.038 | 5.135 / 5.103 | 11.50 / 11.45 | 0.164 |
| T3 | 35.026 / 35.061 | 3.635 / 3.723 | 21.39 / 20.82 | 0.090 |
| T4 | 34.093 / 34.001 | 2.524 / 2.411 | 33.69 / 33.69 | 0.127 |
| T5 | 33.430 / 33.252 | 1.785 / 1.612 | 42.30 / 46.74 | 0.275 |

The model reproduces attenuation and increasing downstream delay. T1 agreement is imposed by the fitted boundary and is not independent evidence. T2–T4 also contributed to fitting q, q′ and m, so their agreement is a consistency check. T5 did not contribute to these spatial fits; its comparison tests extrapolation within the same recorded interval, subject to contact and position errors.

A meaningful discrepancy is the downstream mean-profile residual and the difference between mean-derived m and oscillation-derived m. Finite-tip corrections also change amplitude and phase from the original semi-infinite regression; the finite histories are not a nonlinear refit. Inspect the saved residuals rather than interpreting a smooth curve as exact agreement. Conditional parameter errors, geometry uncertainty, ambient uncertainty and model bias are discussed in [mean-length notes](../validity_checks/mean_lengths_README.md). No total prediction confidence bands are claimed.

## Physical interpretation

In the semi-infinite limit, the mean excess and oscillation amplitude each fall by e over 1/m and 1/q respectively; phase accumulates one radian over 1/q′, corresponding to a delay 1/ω. The finite tip modifies these exact spatial ratios. Mean decay is independent of drive period for fixed material and heat-loss parameters; longer drive periods penetrate farther. In this 200 s run the measured T1-to-T4 lag exceeds one radian, while amplitude remains measurable. A phase lag becomes a time lag through Δt=Δφ/ω. T1, not the commanded setpoint or embedded TEC thermistor, is the rod boundary.

## Remaining integrated comparison

This completes the theoretical-only and experiment–theory displays. A matched numerical coupled TEC–rod simulation must still be added at the same 200 s period, measured positions and closest available settings. Existing 100 s simulator exports cannot be presented as a matched 200 s simulation. The integrated simulation alignment must use requested-setpoint phase, keeping any model rod-boundary tracking error visible. Analytical predictions and simulated data remain labeled separately from measurements.


Update: the [same-period integrated comparison](../integrated_comparison/interpolated_comparison_README.md) is now saved using explicitly interpolated simulation outputs. The exact matched-node limitation remains documented.
