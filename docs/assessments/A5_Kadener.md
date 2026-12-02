# A5 — S18 Evidence, Boundary-Control Analysis, and Angstrom Theory

**Benjamin Nakash-Kadener · November 27, 2026**  
**Repository:** [Wijnaendts_Kadener_Module8](https://github.com/kianw-devel/Wijnaendts_Kadener_Module8)  
**Analysis checkpoint: 1ad082672ad1d960c52eeacc99d75136f8e2c717** PDF filename: `A5_Kadener.pdf`.

## Part 1 — Evidence that the S18 procedure was followed

The [S18 evidence table](../s18_evidence/README.md) links each step, result and departure. [Source files and hashes](../../data/module_08/a5_source_manifest.json) and [reproduction instructions and AI assistance](../module_notes/module_08_modeling_app.md) document the analysis. Raw records remain unchanged.

The rod diameter is 12.7 mm and analysis length 205 mm. T1 defines x=0; T2–T5 are at 27.5, 50, 80 and 107.5 mm. The TEC sensor provides control feedback; T1 measures the rod boundary. The 23.52 °C baseline estimates ambient temperature without independent air thermometry. Geometry bounds are provisional.

## Part 2 — Measured boundary-control comparison

**Question 1. What made the measured TEC temperature track the setpoint, and why?**

Heating and cooling susceptibilities were 0.48724 and 0.19567 °C/PWM, giving r=2.49016. Equal positive and negative PWM therefore did not cancel thermally: zero-centered ub=50 PWM raised the mean above room by 6.57, 6.66 and 6.27 °C at 100, 200 and 300 s. Amplitudes increased from 4.13 to 6.75 to 8.64 °C, while lag decreased from 74.69° to 59.36° to 49.83°—the expected low-pass trend.

At 100 s, positive-only ua=30, ub=10 PWM gave fundamental/residual amplitudes of 1.197/0.046 °C, versus 4.124/0.468 °C for zero-centered PWM. Relative distortion fell from 11.3% to 3.9%. Staying on the heating branch reduced distortion, although the smaller amplitude and different operating temperature also affect this comparison. The amplitude was reduced after a safety stop. [Stage 2](../stage_2/README.md) contains the experimental and simulation comparisons. Residual amplitude means half the residual peak-to-peak range after subtracting the fitted sinusoid.

Feedforward used

$$u_a=\frac{T_a-T_{\mathrm{room}}}{\chi_h},\qquad u_b=\frac{T_b}{\chi_h}.$$

For the common 40±14 °C comparison and room estimate 23.5 °C, ua=33.864 and ub=28.733 PWM, spanning 5.13–62.60 PWM. The original ±16 °C target was reduced for safety. Static feedforward predicts equilibrium temperature but cannot compensate thermal lag.

P used Kp e; PI added Ki∫e dt, with e=Tset−TTEC. Negative commands received the cooling multiplier before saturation; PI used anti-windup. Gain units are PWM/°C and PWM/(°C s); sampling was about 0.85 s.

| 100 s method, 40±14 °C | Kp | Ki | Mean error (°C) | Amplitude ratio | Lag (°) | RMS error (°C) |
|---|---:|---:|---:|---:|---:|---:|
| Feedforward | — | — | −1.435 | 0.249 | 75.19 | 9.681 |
| P only | 20 | 0 | −1.674 | 0.865 | 18.13 | 3.617 |
| Selected PI | 20 | 0.5 | −0.032 | 0.993 | 19.35 | 3.314 |

Mean error is measured minus requested mean; RMS uses measured TEC minus recorded setpoint. None of these intervals saturates. Against retrospective limits of 1 °C mean error, 10% amplitude error and 20° lag, PI passes all three; P fails mean and amplitude; feedforward fails all three. These limits were chosen during analysis, not before acquisition.

Initial same-Kp trials at Kp=1 compared P with PI Ki=0.08: integral action raised the mean from 30.27 to 40.00 °C, but amplitude ratios remained only 0.118 and 0.226. Tuning was therefore necessary; [the trial log](../stage_3/updated_comparison/gain_trial_log.csv) preserves initial and unsuccessful runs.

| Selected PI period (s) | Kp, Ki | Mean TEC (°C) | Amplitude ratio | Lag (°) | RMS error (°C) |
|---|---|---:|---:|---:|---:|
| 100 | 20, 0.5 | 39.968 | 0.993 | 19.35 | 3.314 |
| 200 | 20, 0.5 | 39.998 | 1.015 | 9.68 | 1.691 |
| 300 | 20, 0.5 | 40.003 | 1.016 | 6.43 | 1.131 |

No further retuning was needed at 200 or 300 s. PI improved mean and amplitude, while longer periods reduced lag. It did not improve the 100 s lag relative to P.

![Figure 1: Boundary control](../figures/module_08/01_boundary_control.png)

*Figure 1. Three-cycle 100 s comparisons: feedforward 1468.755–1768.755 s, P 2240.893–2540.893 s and PI 2780.816–3080.816 s. [Source runs and metrics](../stage_3/comparison_tb14/tracking_comparison.csv); selections have disclosed startup/drift limitations.*

The [focused simulation](../stage_3/focused_simulation/README.md), P 100–400 s versus PI 300–600 s at the same Kp=8%/°C, supports this mechanism: adding Ki=0.196%/(°C s) reduced mean error from −2.350 to +0.020 °C and improved amplitude ratio from 0.834 to 0.903, but increased lag from 10.16° to 12.49°. Its rod-T0 feedback differs from experimental TEC feedback. Measured T1, rather than either feedback signal or the requested setpoint, supplies the Angstrom boundary because of intervening contact and thermal lag.

## Part 3 — Experiment, simulation, and theory

**Question 2. What do the characteristic lengths mean in T(x,t)?**

For θ=T−T∞, the rod equation is

$$\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta.$$

Use measured T1 at x=0 and an insulated tip, ∂T/∂x(L,t)=0. With a negligible oscillatory tip correction, the finite mean and semi-infinite oscillation give

$$T(x,t)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}+B_0e^{-qx}\cos(\omega t-q'x+\phi_0).$$

Here m²=ν/κ and (q+iq′)²=(ν+iω)/κ. Where the tip matters, replace the oscillatory exponential transfer with cosh[s(L−x)]/cosh(sL), s=q+iq′. See the [derivation](../module_notes/module_08_angstrom.md) and [finite-tip checks](../stage_6/validity_checks/README.md).

The lengths 1/m, 1/q and 1/q′ describe mean-temperature decay, factor-e amplitude attenuation and one radian of phase lag. Time lag is Δφ/ω. At fixed κ,ν, the mean length is independent of period; longer periods increase oscillatory penetration and phase lengths. Short periods require sensors nearer the base, with enough separation to resolve phase differences.

![Figure 2: Characteristic lengths](../figures/module_08/02_characteristic_lengths.png)

*Figure 2. Five measured intervals listed below; [fit and uncertainty details](../stage_6/validity_checks/mean_lengths_README.md). Curves use the 200 s reference κ=8.671×10⁻⁵ m²/s, ν=8.876×10⁻⁴ s⁻¹; bands are conditional and L=0.205 m is marked.*

Finite-mean lengths of 0.189–0.203 m disagree with the oscillation-derived reference length of 0.313 m. Thus one shared parameter pair does not explain both components. Module 7's m≈5.81 m⁻¹ is also provisional because its stationarity check failed.

**Question 3. How do the measurements determine diffusivity and heat loss?**

First fit each temperature to a constant plus sine and cosine at the recorded frequency. Then fit

$$\ln B=\ln B_0-qx,\qquad\phi=\phi_0-q'x.$$

Expanding (q+iq′)² gives q²−q′²=ν/κ and 2qq′=ω/κ, hence

$$\boxed{\kappa=\frac{\omega}{2qq'},\qquad\nu=\kappa(q^2-q'^2).}$$

Units are m⁻¹ for q,q′, m²/s for κ and s⁻¹ for ν. T1–T4 form the regression set; T5 failed the 100 s settling check and remains diagnostic.

| Period (s) | q (m⁻¹) | q′ (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) |
|---|---:|---:|---:|---:|
| 100 | 19.073±0.274 | 19.552±0.285 | 8.424±0.238 | −1.557±0.404 |
| 200 | 13.651±0.197 | 13.271±0.186 | 8.671±0.246 | 0.888±0.061 |
| 300* | 11.384±0.169 | 10.817±0.262 | 8.504±0.272 | 1.070±0.510 |
| 400* | 10.228±0.150 | 8.751±0.147 | 8.776±0.259 | 2.460±0.179 |
| 500* | 9.336±0.172 | 8.439±0.368 | 7.974±0.329 | 1.271±0.662 |

Errors are conditional one-standard-deviation cycle/position estimates, excluding several systematics. *The last five available cycles at 300–500 s lack proof of five cycles after settling; their results are provisional.*

| Period (s) | Selected interval (s) | Status |
|---|---|---|
| 100 | 1047.060–1547.060 | Qualified T1–T4 |
| 200 | 1918.035–2918.035 | Qualified |
| 300 | 458.638–1958.638 | Provisional |
| 400 | 121.307–2121.307 | Provisional |
| 500 | 26.416–2526.416 | Provisional |

[Source runs](../stage_4/README.md), [long-period selections](../stage_5/available_intervals/selection_manifest.csv) and [residuals](../stage_6/spatial_fits/README.md) preserve traceability. Analysis settling thresholds were successive-cycle changes ≤0.10 °C in mean, ≤5% in amplitude and ≤0.05 rad in phase, followed by five retained cycles.

![Figure 3: Spatial fits](../figures/module_08/03_spatial_fits.png)

*Figure 3. Amplitude/phase fits and finite-mean fits/residuals for the intervals above. [Mean-profile and ambient sensitivity](../stage_6/validity_checks/mean_lengths_README.md).*

Diffusivity remains near 8×10⁻⁵ m²/s, but heat loss is inconsistent. The 400 s ν differs most from the 200 s reference: 8.33 combined conditional standard deviations. Negative 100 s ν contradicts passive heat loss. Neither discrepancy is repaired; incomplete systematic errors limit significance claims.

T4 finite-tip corrections reach 6.04%, 7.75% and 9.66% at 300, 400 and 500 s, exceeding the chosen 5% tolerance. Ambient uncertainty, contact and incomplete settling also limit interpretation. Conditional transverse Biot values of 0.00021–0.00038 support cross-sectional uniformity, but do not independently validate h/k or eliminate finite-length effects.

**Question 4. How well do theory, experiment, and simulation agree?**

Use qualified 200 s data because 300 s lacks settling evidence. The analytical reconstruction uses measured T1, the fitted finite mean and finite-tip oscillatory transfer. T4 amplitude is 2.524 °C measured versus 2.411 °C predicted; T5 is 1.785 versus 1.612 °C, with lag from T1 of 42.30 versus 46.74 s. Attenuation and delay are reproduced reasonably. T1 is imposed and T2–T4 helped fit parameters; T5 is spatially held out within the same run. This tests consistency, not independent prediction.

![Figure 4: Integrated history comparison](../figures/module_08/04_integrated_comparison.png)

*Figure 4. [Measured 200 s pilot](../stage_4/pilot_200s/README.md), 1918.035–2918.035 s; [numerical CSV](../stage_6/integrated_comparison/raw/pi_200s_kp7p843_ki0p19608.csv), 1400–2400 s. Three displayed cycles come from five-cycle windows. Requested-setpoint phase aligns the records; [position interpolation and sensitivity](../stage_6/integrated_comparison/interpolated_comparison_README.md) document approximate sensor matching.*

The numerical boundary differs substantially: mean 40.00 versus 37.465 °C measured, amplitude 13.108 versus 7.446 °C and setpoint lag 8.79° versus 35.77°. Downstream disagreement therefore includes control/boundary error, not just rod transport. Geometry and gains are approximately matched; simulator feedback is rod T0 instead of TEC, ambient is 22 instead of 23.5 °C, and other dynamics are assumed. Interpolation changes downstream amplitudes by up to 0.39 °C.

The experiment demonstrates attenuation, increasing delay and improved boundary tracking with PI. Diffusivity is more consistent across frequency than heat loss. The most useful next measurement is a repeated long-period record with independent ambient monitoring and verified post-settling cycles to test whether the heat-loss discrepancy persists.
