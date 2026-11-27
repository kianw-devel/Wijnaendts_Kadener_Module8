# Module 8: Angstrom analysis notes

[Evidence table](../s18_evidence/README.md) · [A5 review draft](../assessments/a5_angstrom_derivation_plan.md) · [Runnable analysis and limitations](module_08_modeling_app.md)

## Governing equations and derivation

Assume a uniform cross-section, constant properties, axial conduction, linear lateral heat loss, and constant surrounding temperature. For a rod element dx, conservation gives

$$\rho c A\,dx\,\frac{\partial T}{\partial t}=Q(x)-Q(x+dx)-hP\,dx\,(T-T_\infty),\qquad Q=-kA\frac{\partial T}{\partial x}.$$

Divide by dx and take the limit:

$$\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta,\qquad \theta=T-T_\infty,\quad\kappa=\frac{k}{\rho c},\quad\nu=\frac{hP}{\rho c A}.$$

Every term has units K/s. Here κ has units m²/s and ν has units s⁻¹. The measured first-hole sensor T1 supplies the boundary at x=0; the separate TEC thermistor supplies controller feedback.

For the stationary mean, set the time derivative to zero. Then θ''−m²θ=0, with m²=ν/κ. Its general solution is C cosh[m(L−x)]+D sinh[m(L−x)]. The insulated-tip condition θ'(L)=0 sets D=0. The measured mean θ(0)=a₀−T∞ sets C=(a₀−T∞)/cosh(mL), hence

$$\overline{T}(x)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)}.$$

For a harmonic boundary, write θosc=Re[H(x)e^{iωt}]. Substitution gives H''−s²H=0 with s²=(ν+iω)/κ. Choose s=q+iq′ with positive real part. The insulated-tip solution normalized to H(0) is

$$\frac{H(x)}{H(0)}=\frac{\cosh[s(L-x)]}{\cosh(sL)}=e^{-sx}\frac{1+e^{-2s(L-x)}}{1+e^{-2sL}}.$$

Far from the tip correction, H/H(0)≈e⁻ˢˣ, giving amplitude B=B₀e⁻qx and cosine phase φ=φ₀−q′x. Equating real and imaginary parts yields

$$q^2-q'^2=\frac{\nu}{\kappa},\qquad 2qq'=\frac{\omega}{\kappa},\qquad \kappa=\frac{\omega}{2qq'},\qquad\nu=\kappa(q^2-q'^2).$$

The lengths are ℓmean=1/m, ℓamp=1/q and ℓphase=1/q′. The semi-infinite oscillatory boundary condition is decay as x→∞; the actual finite model instead has zero tip gradient. See [finite-length checks](../stage_6/validity_checks/README.md) before using the approximation. The independently fitted mean and oscillatory parameters disagree here; their combined history is an empirical reconstruction, not an exact single-parameter-pair PDE solution.

## Control and raw-PWM interpretation

The signed P/PI command uses e=Tset−TTEC. Negative commands are multiplied by the measured heating/cooling ratio before saturation. Conditional integration prevents growth further into saturation. Raw-PWM diagnostic modes omit compensation and feedback.

For zero-centered PWM with different positive heating/cooling susceptibilities,

$$\chi(u)u=\frac{u_b}{2}(\chi_h+\chi_c)\sin\omega t+\frac{u_b}{2}(\chi_h-\chi_c)|\sin\omega t|.$$

The second term adds a positive mean and even harmonics when heating is stronger. The first-order thermal response attenuates higher harmonics. Therefore sinusoidal PWM can produce a nearly sinusoidal temperature with a shifted mean. The complete equal-susceptibility derivation and numerical checks are retained in [Stage 2](../stage_2/six_case_simulation/README.md).
