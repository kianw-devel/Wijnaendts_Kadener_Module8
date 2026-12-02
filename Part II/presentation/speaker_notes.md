# F1 rehearsal notes

11 slides, planned timing 600 seconds. No backup slides. Suggested split: Benjamin slides 1-5, Kian slides 6-10, both slide 11. Rehearse once with a timer.

**Checkpoint:** slides cite source HEAD 1ad082672ad1d960c52eeacc99d75136f8e2c717. The write-up still says checkpoint pending. Freeze the final reviewed analysis and put the same final pushed hash in both documents before submission.

**How to rehearse:** The full script is about 1446 words. Aim for about 145 words per minute while speaking, leaving brief pauses to point to figures. The per-slide budgets total ten minutes; test them aloud. Time a rehearsal; pacing determines the final length. Benjamin presents slides 1–5, Kian 6–10, and split slide 11.

**Required story coverage:** (1) hardware/software/boundary: slides 2–3; (2) conservation and Fourier law: slides 4–5; (3) measured slopes: slide 6; (4) k and h with units and uncertainty: slides 7–8; (5) credibility, limitations and next measurement: slides 9–11.

## 1. Thermal transport in an aluminum rod (29 s)

**Speaker: Benjamin · Talk clock: 0:00–0:29**

- We asked how periodic heating travels along an aluminum rod, and whether we could use that motion to measure thermal properties.

- We heated the base and measured farther along the rod.

- The oscillations became smaller and arrived later.

- We used both effects to estimate conductivity and side heat loss.

- Our main conclusion is that diffusivity was relatively consistent across periods, while the heat-loss estimates exposed limitations in our data and model.

F1 team presentation | December 2, 2026

## 2. Six synchronized sensors define the experiment (56 s)

**Speaker: Benjamin · Talk clock: 0:29–1:25**

- Six thermistors form voltage-divider circuits.

- The Arduino reads and averages their analog signals, converts them to temperatures, and sends synchronized records to the laptop.

- The Python GUI displays and saves those records and calculates the controller command.

- The H-bridge uses the command’s sign to select heating or cooling and its magnitude to set PWM duty.

- A0, embedded in the TEC, is our feedback and safety sensor.

- T1 is in the first rod hole and defines position zero.

- This distinction matters: contact and thermal lag mean that the temperature entering the rod is different from the requested setpoint and from A0.

- We therefore use measured T1 as the boundary condition for the rod analysis.

- Startup at zero output, software limits, and the physical cutoff remain part of the apparatus.

- The raw files retain startup and setting changes.

Source: final thermal-transport analysis, apparatus section; docs/sensor_map

## 3. PI corrected mean and amplitude tracking (60 s)

**Speaker: Benjamin · Talk clock: 1:25–2:25**

- Symmetric raw PWM did not guarantee symmetric temperature, because heating and cooling had different measured susceptibilities.

- We used that calibration to compensate negative feedback commands before saturation.

- Static feedforward used the calibration but had no correction for instantaneous tracking error.

- In this common 100-second comparison, its measured amplitude was only about one quarter of the requested amplitude.

- Adding integral action at the same proportional gain brought the mean error close to zero and the amplitude ratio close to one.

- It did not remove the phase lag: PI still lagged by about nineteen degrees.

- We reduced the requested amplitude from sixteen to fourteen degrees after safety-limited trials and compared methods at those same settings.

- Our retrospective limits were one degree of mean error, ten percent amplitude error, and twenty degrees of lag.

- These selected PI intervals met those criteria; that does not mean every trial did.

Source: docs/stage_3/comparison_tb14/tracking_comparison.csv; A5 Question 1

## 4. Derivation 1: balance energy on a short rod segment (51 s)

**Speaker: Benjamin · Talk clock: 2:25–3:16**

- We start with conservation of energy on a small rod segment of length dx and cross-sectional area A.

- Its volume is A dx, so its heat capacity is density times specific heat times that volume.

- Multiplying by the temperature’s rate of change gives the stored-energy term on the left.

- Heat enters axially at x and leaves at x plus dx.

- The segment also loses heat to the room through its exposed side area, P dx.

- Newton’s cooling law makes that loss h P dx times the excess temperature.

- Next, expand the outgoing heat flow to first order in dx.

- Subtracting it from the incoming flow leaves minus the derivative of Q times dx.

- Divide the whole balance by dx to obtain the final equation.

Source: final thermal-transport analysis, governing model

## 5. Derivation 2: Fourier’s law gives the rod equation (54 s)

**Speaker: Benjamin · Talk clock: 3:16–4:10**

- Now apply Fourier’s law: axial heat flow is minus k A times the temperature gradient.

- With constant conductivity and area, differentiating gives the positive second-derivative term shown on the first line.

- Substituting into our energy balance gives the dimensional rod equation.

- Define excess temperature relative to a constant room temperature, then divide by density times specific heat times area.

- This defines thermal diffusivity kappa and side-loss rate nu.

- Kappa has units square meters per second, nu inverse seconds, and every term in the reduced equation has units kelvin per second.

- We assume each cross-section has one temperature, constant properties, and linear side loss.

- Measured T1 supplies the time-dependent base boundary; the finite model uses zero axial temperature gradient at the tip.

- Kian will now connect this equation to the measurements.

Source: final thermal-transport analysis, governing model and boundary conditions

## 6. Amplitude decay and phase delay give two slopes (56 s)

**Speaker: Kian · Talk clock: 4:10–5:06**

- We analyze the data in two stages.

- First, at each sensor, we fit a mean plus sine and cosine at the known forcing frequency.

- This gives a mean temperature, fundamental amplitude, and phase.

- We use a cosine phase convention consistently, and unwrap phases before the spatial fit so that an artificial jump by two pi does not become a false slope.

- Second, we fit the spatial trends.

- The left plot shows log amplitude falling approximately linearly with position.

- Its negative slope is q, the amplitude-decay coefficient.

- The right plot shows phase falling with position, giving q prime.

- These plots use the 200-second record and T1 through T4.

- T5 remains a diagnostic rather than being silently discarded.

- Attenuation alone cannot separate diffusion from heat loss.

- Phase supplies the second independent measurement needed for that separation.

Source: docs/stage_6/spatial_fits/sensor_spatial_residuals.csv, 1918.035-2918.035 s

## 7. The oscillatory solution connects the slopes to κ and ν (66 s)

**Speaker: Kian · Talk clock: 5:06–6:12**

- Theta is temperature above the surrounding room.

- This complex expression represents its oscillatory component; the physical temperature oscillation is its real part.

- The factor exp of minus q x describes amplitude decay, while q prime x gives the downstream phase lag.

- Substituting into the rod equation gives i omega equals kappa times q plus i q prime squared, minus nu.

- Expanding the square and matching real parts gives zero equals kappa times q squared minus q prime squared, minus nu.

- Matching imaginary parts gives omega equals two kappa q q prime.

- Rearranging gives the two parameter formulas shown here.

- Both measured slopes are needed: their product gives thermal diffusivity, and the difference of their squares gives the side-loss rate.

- The dimensional checks give square meters per second for kappa and inverse seconds for nu.

- Using our 200-second slopes gives the representative values below.

- We then convert these transport parameters into conductivity and effective heat transfer on the next slide.

Source: final thermal-transport analysis, harmonic inference; 200 s representative record

## 8. Convert κ and ν into k and h, with dimensional checks (69 s)

**Speaker: Kian · Talk clock: 6:12–7:21**

- Rho is density, c is specific heat, capital P is the perimeter of the rod cross-section, and d is rod diameter.

- To obtain material conductivity, multiply diffusivity by density and specific heat.

- Density times specific heat has units joules per cubic meter kelvin, so multiplying by square meters per second gives watts per meter kelvin.

- To obtain h, multiply the side-loss rate by density times specific heat and by area over perimeter.

- For a circular rod this last ratio is diameter over four and has units meters.

- The resulting h has units watts per square meter kelvin.

- Our representative 200-second result is k equal to 210 plus or minus 9 and effective h equal to 6.82 plus or minus 0.49 in those units.

- The reported errors are conditional standard deviations from joint cycle resampling, position perturbations, and shared material scenarios.

- They preserve covariance between the slopes.

- They do not fully include contact errors, ambient drift, incomplete settling, or model bias, so we must assess credibility separately.

Source: Part II/results/physical_properties.csv; material assumptions and joint Monte Carlo analysis

## 9. Heat-loss estimates disagree across frequency (56 s)

**Speaker: Kian · Talk clock: 7:21–8:17**

- A crucial model test is whether different periods give compatible properties.

- The conductivity estimates cluster around a similar scale, although they lie above the nominal literature comparisons shown in gray.

- The heat-loss estimates are much less consistent.

- At 100 seconds the inferred loss is negative, which is not physical for passive cooling to the room under this model.

- At longer periods the estimates are positive but vary substantially.

- We retain that disagreement as evidence of a limitation instead of replacing the negative value.

- The uncertainties include cycle variation, position perturbations, and shared material assumptions, but they do not capture every systematic effect.

- In particular, the longer-period selections contain five available cycles without fully demonstrating five cycles after verified settling.

- Therefore we treat those results as provisional and do not combine them into one precise heat-transfer coefficient.

Source: Part II/results/physical_properties.csv; conditional Monte Carlo SDs

## 10. Radial uniformity and finite length require separate checks (59 s)

**Speaker: Kian · Talk clock: 8:17–9:16**

- The transverse Biot number compares resistance to conduction inside a cross-section with resistance to heat transfer at its surface.

- The very small conditional value supports treating each cross-section as having one temperature.

- It does not show that the rod is effectively infinite.

- The finite-tip check asks a different question: does the end boundary appreciably change amplitude and phase at a retained sensor?

- That correction depends on both the forcing period and the sensor’s distance from the tip.

- At T4, the longer-period corrections shown here exceed our selected five-percent tolerance, so an unqualified semi-infinite interpretation is not justified there.

- A further consistency check compares the mean-profile estimate of m squared with nu over kappa from the periodic fits.

- Those disagree at 200 seconds.

- Together, these checks show why a visually smooth waveform and small Biot number are insufficient to establish the whole model.

Source: Part II/results/final_validity_checks.csv, finite_tip_checks.csv; Stage 6 mean fits

## 11. Diffusion is clearer than a single heat-loss coefficient (44 s)

**Speaker: Both · Talk clock: 9:16–10:00**

- Our connected result is that the apparatus produced a measurable thermal boundary, and the rod showed both attenuation and delay.

- PI greatly improved mean and amplitude tracking, while phase lag remained.

- Using both spatial slopes gave diffusivity near eight times ten to the minus five square meters per second, but did not establish one reliable side-loss coefficient.

- The most useful next measurement would repeat a long-period run with independent ambient monitoring and verified post-settling cycles.

- That would help separate incomplete settling and room drift from a genuine failure of the transport model.

- These are the conclusions we can defend from the recorded evidence.

Source: final thermal-transport analysis, conclusions and systematic-error discussion

