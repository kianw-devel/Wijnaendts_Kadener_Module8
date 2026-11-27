# A5 — Boundary control and Angstrom theory

**Benjamin Nakash-Kadener · November 27, 2026**  
**Repository:** [Wijnaendts_Kadener_Module8](https://github.com/kianw-devel/Wijnaendts_Kadener_Module8)  
**Analysis checkpoint: PENDING REVIEW AND COMMIT.** This draft and its analysis are not yet a cited pushed checkpoint. Eventual PDF: `A5_Kadener.pdf`.

## Evidence

The [S18.1–S18.10 evidence table](../s18_evidence/README.md) records results, links and departures. [Source hashes](../../data/module_08/a5_source_manifest.json) identify original files; [analysis instructions](../module_notes/module_08_modeling_app.md) describe the code and AI assistance. Figure captions identify intervals. Raw records retain startup, transitions and unsuccessful trials.

Rod diameter is 12.7 mm; analysis length is 205 mm. T1 defines x=0, with T2–T5 at 27.5, 50, 80 and 107.5 mm. The separate TEC thermistor supplies feedback and safety. The apparatus baseline averaged 23.52 °C; it is an ambient estimate, not independent air thermometry. Geometry bounds remain provisional. Five measured cycles are available at each production period, but the 300–500 s selections do not demonstrate five cycles **after** a settling pass; those results remain provisional.

## 1. What improved temperature tracking?

Sinusoidal PWM did not guarantee temperature with the requested mean, amplitude or phase. Heating susceptibility was 0.48724 °C/PWM and cooling susceptibility 0.19567 °C/PWM, giving ratio r=2.49016. Zero-centered PWM therefore did not cancel thermally. With amplitude ub=50 PWM, the fitted mean-minus-room temperatures were 6.57, 6.66 and 6.27 °C at periods 100, 200 and 300 s. Temperature amplitudes increased from 4.13 to 6.75 to 8.64 °C and lags decreased from 74.69° to 59.36° to 49.83°. These trends support thermal low-pass filtering and unequal heating/cooling response.

The positive-only 100 s run used ua=30, ub=10 PWM after a larger command caused a safety stop. Its fundamental amplitude was 1.197 °C and residual amplitude 0.046 °C, versus 4.124 and 0.468 °C for zero-centered PWM. Residual amplitude is half the residual peak-to-peak range after subtracting the fitted mean and fundamental. Relative distortion decreased from about 11.3% to 3.9%. Remaining on one branch plausibly reduced gain-switching distortion, but the changed amplitude and operating temperature confound a polarity-only interpretation. [Stage 2](../stage_2/README.md) retains experimental plots, numerical comparisons and the analytical check.

Static feedforward used

$$u_a=\frac{T_a-T_{\mathrm{room}}}{\chi_h},\qquad u_b=\frac{T_b}{\chi_h}.$$

The actual common comparison used Ta=40 °C, Tb=14 °C and room estimate 23.5 °C, giving ua=33.864 and ub=28.733 PWM, a positive range of 5.13–62.60. The original ±16 °C target was reduced following safety-limited trials; these results do not establish achievement of that original target. Static calibration predicts equilibrium temperature but cannot remove dynamic attenuation and lag.

P used Kp e and PI used Kp e+Ki∫e dt, where e=Tset−TTEC. Negative commands received the measured cooling factor before saturation; PI retained anti-windup. Kp units are PWM/°C and Ki units PWM/(°C s); sample interval was about 0.85 s.

| 100 s method, 40±14 °C | Kp | Ki | Mean error (°C) | Amplitude ratio | Lag (°) | RMS error (°C) |
|---|---:|---:|---:|---:|---:|---:|
| Feedforward | — | — | −1.435 | 0.249 | 75.19 | 9.681 |
| P only | 20 | 0 | −1.674 | 0.865 | 18.13 | 3.617 |
| Selected PI | 20 | 0.5 | −0.032 | 0.993 | 19.35 | 3.314 |

Mean error is measured mean minus requested mean; RMS uses measured TEC minus recorded setpoint over the same interval. None of these selections saturates. Retrospective tolerances were |mean error|≤1 °C, amplitude ratio within 10% of one, and |lag|≤20°. PI meets all three; P misses mean and amplitude; feedforward misses all three. These analysis limits were not declared before acquisition and do not certify settling.

Initial P-only Kp=1 and initial PI Kp=1, Ki=0.08 at the original 16 °C amplitude isolate adding integral action: mean TEC increased from about 30.27 to 40.00 °C, but amplitude ratios remained 0.118 and 0.226 and PI lag was large. Later gain trials motivated tuning and the reduced target. [The full trial log](../stage_3/updated_comparison/gain_trial_log.csv) retains unsuccessful attempts and safety stops.

| Selected PI period (s) | Kp, Ki | Mean TEC (°C) | Amplitude ratio | Lag (°) | RMS error (°C) |
|---|---|---:|---:|---:|---:|
| 100 | 20, 0.5 | 39.968 | 0.993 | 19.35 | 3.314 |
| 200 | 20, 0.5 | 39.998 | 1.015 | 9.68 | 1.691 |
| 300 | 20, 0.5 | 40.003 | 1.016 | 6.43 | 1.131 |

The selected gains carried to 200 and 300 s were retained without further retuning; [post-startup intervals and earlier attempts](../stage_3/README.md) document this. Longer periods improved dynamic tracking. Integral action improved mean and amplitude but did not improve the 100 s phase lag relative to P alone. Small mean error alone would conceal that limitation.

![Figure 1: Boundary control](../figures/module_08/01_boundary_control.png)

*Figure 1. A: common-setting physical 100 s trials, three-cycle intervals: feedforward 1468.755–1768.755 s, P 2240.893–2540.893 s, PI 2780.816–3080.816 s; exact files in the [comparison CSV](../stage_3/comparison_tb14/tracking_comparison.csv). These approximately periodic selections retain disclosed drift/startup limits. B: [focused numerical exports](../stage_3/focused_simulation/README.md), P 100–400 s and PI 300–600 s, both Kp=8%/°C; PI adds Ki=0.196%/(°C s), equivalent to approximately 20.4 and 0.4998 in PWM units. Simulated rod-T0 mean error improves from −2.350 to +0.020 °C and amplitude ratio from 0.834 to 0.903, while lag increases from 10.16° to 12.49°. Simulator feedback is rod T0; physical feedback is TEC, limiting direct quantitative equivalence.*

T1 supplies the Angstrom boundary because it measures the rod at x=0. Thermal/contact lag separates that signal from both the TEC temperature and requested setpoint.

## 2. What do the characteristic lengths mean?

With θ=T−T∞, axial diffusion with linear lateral loss gives

$$\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta.$$

The finite model uses measured T1 at x=0 and insulated-tip condition ∂T/∂x(L,t)=0. Where the tip correction is negligible for the oscillation, the combined finite-mean/semi-infinite-oscillation expression is

$$T(x,t)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}+B_0e^{-qx}\cos(\omega t-q'x+\phi_0).$$

Here m²=ν/κ and (q+iq′)²=(ν+iω)/κ. The semi-infinite oscillatory condition is downstream decay. The exact finite transfer instead is cosh[s(L−x)]/cosh(sL), s=q+iq′. [Derivation](../module_notes/module_08_angstrom.md) and [tip checks](../stage_6/validity_checks/README.md) support the chosen form.

The mean length 1/m sets the underlying steady excess-temperature decay; amplitude length 1/q gives factor-e attenuation; phase length 1/q′ gives one radian of lag. Time lag is Δφ/ω. For fixed κ,ν, mean length is independent of period, while longer periods increase amplitude penetration and phase lengths. Short periods require sensors nearer the base to retain measurable oscillations; excessive clustering makes phase differences difficult to resolve.

![Figure 2: Characteristic lengths](../figures/module_08/02_characteristic_lengths.png)

*Figure 2. [Mean-length fits and uncertainty method](../stage_6/validity_checks/mean_lengths_README.md). Points use the five measured windows below. Curves hold the positive-loss 200 s reference κ=8.671×10⁻⁵ m²/s and ν=8.876×10⁻⁴ s⁻¹ fixed over 100–500 s. Conditional bands and L=0.205 m are shown. Independent finite-mean lengths are about 0.189–0.203 m, whereas the oscillation-derived reference mean length is about 0.313 m. The reference is illustrative, not a compatible pooled estimate.*

This mismatch means the independently fitted mean and oscillations form an empirical reconstruction rather than validation of one consistent physical parameter pair. The earlier Module 7 estimate m≈5.81 m⁻¹ is also provisional because its stationarity check failed; it is not an accepted independent benchmark.

## 3. How do measurements determine transport parameters?

Each retained temperature was fitted to constant+sine+cosine at its recorded frequency. Spatial fits then used

$$\ln B=\ln B_0-qx,\qquad\phi=\phi_0-q'x.$$

Substitution of s=q+iq′ into the heat equation gives q²−q′²=ν/κ and 2qq′=ω/κ. Therefore

$$\boxed{\kappa=\frac{\omega}{2qq'},\qquad\nu=\kappa(q^2-q'^2).}$$

q,q′ have units m⁻¹, κ m²/s and ν s⁻¹. T1–T4 form the fixed spatial regression set. T5 failed the chosen 100 s settling check and remains a separate diagnostic.

| Period (s) | q (m⁻¹) | q′ (m⁻¹) | κ (10⁻⁵ m²/s) | ν (10⁻³ s⁻¹) |
|---|---:|---:|---:|---:|
| 100 | 19.073±0.274 | 19.552±0.285 | 8.424±0.238 | −1.557±0.404 |
| 200 | 13.651±0.197 | 13.271±0.186 | 8.671±0.246 | 0.888±0.061 |
| 300* | 11.384±0.169 | 10.817±0.262 | 8.504±0.272 | 1.070±0.510 |
| 400* | 10.228±0.150 | 8.751±0.147 | 8.776±0.259 | 2.460±0.179 |
| 500* | 9.336±0.172 | 8.439±0.368 | 7.974±0.329 | 1.271±0.662 |

Uncertainties are conditional one-standard-deviation cycle/position estimates, not total errors. Asterisks mark provisional intervals. Ambient, contact, finite-tip and other systematic effects are incompletely represented.

| Period (s) | Raw selected interval (s) | Qualification |
|---|---|---|
| 100 | 1047.060–1547.060 | Pilot-qualified T1–T4 |
| 200 | 1918.035–2918.035 | Pilot-qualified |
| 300 | 458.638–1958.638 | Provisional |
| 400 | 121.307–2121.307 | Provisional |
| 500 | 26.416–2526.416 | Provisional |

[100/200 s sources](../stage_4/README.md) and [300–500 s manifest](../stage_5/available_intervals/selection_manifest.csv) identify files and cycle origins. Analysis settling thresholds were successive-cycle mean change≤0.10 °C, amplitude change≤5% and phase change≤0.05 rad, with consecutive passes and five retained cycles. These are analysis choices, not instructor-mandated constants. [Residuals and window sensitivity](../stage_6/spatial_fits/README.md) remain saved.

![Figure 3: Spatial fits](../figures/module_08/03_spatial_fits.png)

*Figure 3. A: amplitude and phase fits at the five measured intervals above. B: finite-mean fits, residuals and ambient sensitivity; [full mean analysis](../stage_6/validity_checks/mean_lengths_README.md). All plotted derivatives retain their original raw sources.*

Diffusivity stays near 8×10⁻⁵ m²/s, but inferred heat loss is inconsistent. The 400 s ν differs from the 200 s reference by 8.33 combined conditional standard deviations, the largest standardized discrepancy. The negative 100 s ν is qualitatively incompatible with passive positive-loss theory and was not silently repaired. Incomplete systematic uncertainties prevent a definitive total-error significance claim.

Finite-tip complex-amplitude corrections at T4 are 6.04%, 7.75% and 9.66% for 300, 400 and 500 s, exceeding the chosen 5% approximation tolerance. Their simple slopes therefore have finite-length limitations. Mean fits also depend on assumed ambient and the short sensor array. Model-conditional transverse Biot estimates are small, about 0.00021–0.00038 using d/4 and the fitted mean relation, but are not independent validation of h/k. [The validity report](../stage_6/validity_checks/README.md) separates radial uniformity from finite-length validity.

## 4. How well do theory, experiment and simulation agree?

The integrated comparison uses qualified 200 s data because the default 300 s record lacks adequate settling evidence. Analytical traces use measured T1 mean, amplitude and phase, an independently fitted finite mean, and finite-tip oscillatory transfer. Downstream attenuation is reproduced reasonably: measured T4 amplitude is 2.524 °C versus 2.411 °C predicted. At T5, measured amplitude is 1.785 versus 1.612 °C and lag from T1 is 42.30 versus 46.74 s. T1 agreement is imposed and T2–T4 helped fit parameters. T5 is held out spatially but belongs to the same run: this is a consistency check, not independent validation.

![Figure 4: Integrated history comparison](../figures/module_08/04_integrated_comparison.png)

*Figure 4. Measurement: [200 s pilot](../stage_4/pilot_200s/README.md), 1918.035–2918.035 s. Numerical source: [preserved coupled-model CSV](../stage_6/integrated_comparison/raw/pi_200s_kp7p843_ki0p19608.csv), 1400–2400 s. Panels show three cycles within the selected five-cycle windows at the base and two downstream positions. Sources align by requested-setpoint phase, preserving boundary lag differences. [Mapping and sensitivity](../stage_6/integrated_comparison/interpolated_comparison_README.md) document interpolation between exported simulation positions: approximate matching, not exact matched-node output.*

The numerical model reproduces attenuation and delay, but its boundary already differs: mean 40.00 versus 37.465 °C measured, amplitude 13.108 versus 7.446 °C, and lag relative to setpoint 8.79° versus 35.77°. These differences propagate downstream and cannot be assigned to rod diffusivity alone. The simulator feeds back rod T0, while the apparatus feeds back TEC; simulated ambient is 22 °C versus historical 23.5 °C in analysis. Geometry and gains are approximately matched, other model parameters/sensor lag are assumed, and export metadata are not a full settings history. Alternative interpolation changes downstream fundamentals by up to about 0.39 °C, a sensitivity estimate rather than a validated error bound.

The measurements support thermal attenuation and increasing delay with distance and show how integral action improves the driven boundary. They support a diffusivity scale more consistently than a single heat-loss coefficient. Incomplete settling, ambient uncertainty and finite-tip effects limit that conclusion. The single most useful next measurement would be a repeated long-period record with independent ambient monitoring and verified post-settling cycles, testing whether the heat-loss discrepancy persists. That extension was not performed; this report preserves the available evidence and its shortcomings.
