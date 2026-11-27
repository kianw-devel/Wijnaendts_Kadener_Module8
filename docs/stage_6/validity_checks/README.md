# Characteristic lengths and conditional validity checks

Updated Stage 6 mean-length uncertainty and Module 7 comparison: [independent mean lengths](mean_lengths_README.md). Reproduce both scripts in the order stated there; the second adds fitted 1/m points and L to the figure.


Reproduce from the repository root:

```bash
python3 python/analysis/check_characteristic_lengths.py
```

Inputs: [five-period spatial fits](../spatial_fits/README.md) and [measured sensor map](../../sensor_map/README.md). Raw data remain unchanged. The 300–500 s windows are provisional, with insufficient evidence for five post-settling cycles.

## Characteristic lengths

Use θ(x,t) = θ₀ exp(−mx) + B₀ exp(−qx) cos(ωt − q′x + φ₀) for the semi-infinite approximation, where m²=ν/κ and (q+iq′)²=(ν+iω)/κ. The first term describes the stationary mean; the second describes the settled oscillation. At x=0 the measured T1 waveform supplies the boundary; θ tends to zero far downstream. For an insulated finite tip, replace each exponential by cosh[s(L−x)]/cosh(sL), with s=m for the mean and s=q+iq′ for the oscillation; the tip condition is ∂θ/∂x(L)=0.

The curves use the positive-loss **200 s measured pilot**: κ=8.6708e-05 m²/s and ν=0.00088762 s⁻¹. This is an illustrative reference, not a pooled or final material estimate. Its mean-decay length is 0.3125 m. Markers show individual-period fitted lengths with propagated conditional SDs. Squares denote provisional runs. Shading is a conditional 95% sensitivity band using independent marginal κ and ν errors; covariance and systematic uncertainties are omitted. The 100 s negative ν cannot supply a real positive-loss mean length and is not silently repaired.

![Characteristic lengths](characteristic_lengths.png)

1/m is the mean-temperature e-fold distance; 1/q is the oscillation-amplitude e-fold distance; 1/q′ is the distance accumulating one radian of lag, not a wavelength. Longer periods penetrate farther and accumulate less phase per distance. The mean length is independent of forcing period for fixed physical parameters. Period-dependent inferred heat loss is evidence to investigate, not a reason to assign a different material to each run.

## Finite-length check

For oscillations, compare the complex finite-tip transfer F=cosh[s(L−x)]/cosh(sL) with E=exp(−sx). Report |F/E−1|, amplitude change and phase change in [oscillatory_finite_length.csv](oscillatory_finite_length.csv). A **5% complex relative-error tolerance** is an explicit analysis choice, not an instructor requirement. The largest error for retained T1–T4 is 9.66%. T4 exceeds that tolerance at 300 s (6.04%), 400 s (7.75%) and 500 s (9.66%). Thus the current T1–T4 semi-infinite fits at those periods require a finite-length refit or an explicitly justified sensor/tolerance choice before final inference; do not silently drop T4 to improve agreement. This is a conditional insulated-tip check using inferred q,q′, not independent proof of the tip condition. T5 is also tabulated but was excluded from the fixed spatial fit.

The mean profile has a different penetration length and must be checked separately. [mean_finite_length.csv](mean_finite_length.csv) uses |F−E|/|F| for real m. Across the ambient sensitivity scenarios and retained positions, errors range from 0.00% to 12.52%. A small oscillatory end correction therefore does not establish that the mean is semi-infinite.

## Mean profile and transverse Biot check

Fit the measured temporal means at T1–T4 with the measured T1 mean fixed as boundary. Fit one positive m separately for finite and semi-infinite forms. Ambient 23.5 °C is a historical apparatus estimate, **not a verified contemporaneous independent room measurement**. Refit at 22 and 26 °C only as sensitivity scenarios; neither is asserted to be the actual ambient. These short-array mean fits remain provisional. The linked independent-mean analysis adds conditional uncertainties; a complete physical uncertainty budget is still unavailable. Their RMS residuals cannot alone establish a correct tip condition.

![Mean profiles and residuals](mean_profile_comparison.png)

For a circular rod, A/P=d/4. From m²=hP/(kA), the model-implied transverse Biot number is Bi=h(A/P)/k=m²(d/4)². Finite-mean fits give Bi between 0.000214 and 0.00038; using radius instead gives twice these values. These are well below the conventional 0.1 screening threshold, supporting approximately uniform cross-sections **conditional on the fin model**. This is not an independent measurement of h or k, and does not test thermistor contact or sensor lag. It is a radial conclusion, separate from axial finite-length validity. No unverified literature k or measured h is invented.

[Mean fit results](mean_profile_sensitivity.csv), [mean residuals](mean_profile_residuals.csv), and [length curves](characteristic_lengths.csv) preserve the numerical calculations. The mean fit identifies h/k=m²A/P; it cannot separate conductivity k from convection h. An independent material-property/heat-loss constraint would be needed for an independent Biot check.

## What remains

The [integrated comparison](../integrated_comparison/interpolated_comparison_README.md) is now saved with interpolation and configuration limitations documented. Keep negative 100 s heat loss, ambient uncertainty, provisional settling at 300–500 s, coordinate uncertainty and differences in feedback/sensor configuration visible in A5. These checks do not turn provisional measurements into fully qualified production records.
