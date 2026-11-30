# Material inputs and source limitations

Source access date: November 30, 2026. Rod alloy/temper is the course identification 6061-T6, not a composition measurement.

[Kaiser Aluminum, alloy 6061 technical data](https://online.kaiseraluminum.com/depot/PublicProductInformation/Document/1011/Kaiser_Aluminum_Soft_Alloy_Tube.pdf) gives nominal density 2.70 g/cm³ and T6 conductivity 167 W/(m K) at 20 °C. Its specific heat is 0.214 BTU/(lb °F) at 100 °C, approximately 896 J/(kg K). The PDF metric specific-heat unit appears inconsistent with the English value; the analysis uses the converted English value, supported by conventional 6061 data, rather than interpreting 0.896 literally as J/(kg K).

[NIST 6061-T6 correlation](https://www.nist.gov/mml/acmd/aluminum-6061-t6-uns-aa96061) supplies polynomial coefficients valid only up to 300 K. Evaluated at 300 K, they give k=155.319 W/(m K) and c=953.864 J/(kg K). No extrapolation to the hotter rod was made. NIST lists curve-fit error relative to source data (0.5% for k and 5% for c); this is not a certified uncertainty for our rod. The page is archived/no longer updated.

The nominal 155.3–167 W/(m K) span compares two published references, not an accepted manufacturing tolerance or statistical confidence interval. Temperature, alloy/temper and source differences matter. Our estimates exceed both; no parameters were adjusted to force agreement.

## Explicit uncertainty assumptions

Use ρ=2700 kg/m³ with an analyst-assumed uniform ±1% bound and c=896 J/(kg K) with an analyst-assumed uniform ±5% bound. Neither bound is source-certified. They are transparent sensitivity assumptions, not measured material errors or a complete temperature-dependence model. c=953.864 from NIST at 300 K gives a separate +6.46% sensitivity in both k and h, outside the ±5% scenario; the nominal uncertainty therefore cannot be called exhaustive.

The diameter bound ±0.025 mm and analysis-length bound ±1 mm are provisional geometry inputs. Joint position/cycle sampling carries forward Part I's simplified independent coordinate perturbations; true shared-endpoint correlations remain unresolved. Period timing is treated exact because no clock calibration uncertainty was recorded. L uncertainty is included in Part I's mean fit, not in q/q′ or dimensional k/h, where L does not enter directly.
