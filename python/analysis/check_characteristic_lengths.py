"""Measured-parameter length curves and conditional insulated-tip validity checks.
Run from the repository root; original measurements are read only.
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/stage_6/validity_checks';OUT.mkdir(parents=True,exist_ok=True)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def save(name,rows):
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
r=read(ROOT/'docs/stage_6/spatial_fits/transport_results.csv')
sensors=read(ROOT/'docs/stage_6/spatial_fits/sensor_spatial_residuals.csv')
d=.0127;L=.205;positions=[0,.0275,.05,.08,.1075]
# The 200 s qualified pilot provides a positive-loss reference, not a pooled fit.
ref=r[1];kap=float(ref['kappa_m2_s']);nu=float(ref['nu_per_s'])
period=np.linspace(100,500,401);omega=2*np.pi/period
s=np.sqrt((nu+1j*omega)/kap);m=np.sqrt(nu/kap)
curves=[np.full_like(period,1/m),1/s.real,1/s.imag]
# Conditional bands propagate the saved 200 s marginal SDs independently.
# This ignores covariance and systematic errors; do not interpret as full CI.
rng=np.random.default_rng(41);K=rng.normal(kap,float(ref['kappa_m2_s_sd']),4000);N=rng.normal(nu,float(ref['nu_per_s_sd']),4000)
mask=(K>0)&(N>0);K=K[mask,None];N=N[mask,None];S=np.sqrt((N+1j*omega)/K)
samples=[np.broadcast_to(np.sqrt(K/N),S.shape),1/S.real,1/S.imag]
fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True)
labels=['Mean decay 1/m','Amplitude decay 1/q','One-radian phase length 1/q′'];colors=['black','tab:blue','tab:orange'];lengthrows=[]
for j,(curve,sample,label,color) in enumerate(zip(curves,samples,labels,colors)):
 low,high=np.percentile(sample,[2.5,97.5],axis=0);ax.plot(period,curve,label=label,color=color);ax.fill_between(period,low,high,color=color,alpha=.12)
 for i,t in enumerate(period):lengthrows.append(dict(period_s=t,length=label,value_m=curve[i],conditional_low95_m=low[i],conditional_high95_m=high[i]))
for rr in r:
 t=float(rr['period_s'])
 for key,color in [('q_per_m','tab:blue'),('qprime_per_m','tab:orange')]:
  v=float(rr[key]);sd=float(rr[key+'_sd']);ax.errorbar(t,1/v,yerr=sd/v**2,fmt='o' if t<300 else 's',color=color,capsize=3)
ax.set(xlabel='Forcing period (s)',ylabel='Characteristic length (m)',title='Measured 200 s reference model; markers: individual period fits');ax.legend();ax.grid(alpha=.2);fig.savefig(OUT/'characteristic_lengths.png',dpi=170);plt.close(fig);save('characteristic_lengths.csv',lengthrows)
# Compare exact insulated-tip and decaying solutions at every planned sensor.
checks=[]
for rr in r:
 z=complex(float(rr['q_per_m']),float(rr['qprime_per_m']))
 for i,x in enumerate(positions):
  ratio=(1+np.exp(-2*z*(L-x)))/(1+np.exp(-2*z*L))
  checks.append(dict(period_s=rr['period_s'],sensor=f'T{i+1}',x_m=x,retained_for_spatial_fit=i<4,complex_relative_error=abs(ratio-1),amplitude_relative_change=abs(ratio)-1,phase_change_rad=np.angle(ratio),passes_5percent_complex_error=abs(ratio-1)<.05))
save('oscillatory_finite_length.csv',checks)
# Mean-profile sensitivity: measured fitted means, fixed measured T1 boundary.
# Ambient is assumed, not inferred from the heated rod. Ambient choices are
# sensitivity scenarios, not measurements or an uncertainty distribution.
grid=np.linspace(.001,40,100000);meanrows=[];residualrows=[]
for rr in r:
 t=int(rr['period_s']);ss=[v for v in sensors if int(v['period_s'])==t];x=np.array([float(v['x_m']) for v in ss]);T=np.array([float(v['mean_C']) for v in ss])
 for ambient in [22,23.5,26]:
  theta=T-ambient
  for model in ['finite_insulated_tip','semi_infinite']:
   shape=np.cosh(grid[:,None]*(L-x))/np.cosh(grid[:,None]*L) if model.startswith('finite') else np.exp(-grid[:,None]*x)
   prediction=theta[0]*shape;j=np.argmin(np.sum((prediction-theta)**2,axis=1));mm=grid[j];pred=prediction[j]+ambient
   # Eliminating h/k from m²=hP/(kA) gives Bi_(A/P)=m²(A/P)².
   bi=mm**2*(d/4)**2
   meanrows.append(dict(period_s=t,assumed_ambient_C=ambient,model=model,m_per_m=mm,decay_length_m=1/mm,mL=mm*L,rms_residual_C=np.sqrt(np.mean((pred-T)**2)),effective_Bi_A_over_P=bi,effective_Bi_radius=2*bi))
   for i,xx in enumerate(x):residualrows.append(dict(period_s=t,assumed_ambient_C=ambient,model=model,sensor=f'T{i+1}',x_m=xx,measured_mean_C=T[i],predicted_mean_C=pred[i],residual_C=T[i]-pred[i]))
save('mean_profile_sensitivity.csv',meanrows);save('mean_profile_residuals.csv',residualrows)
meancheck=[]
for v in meanrows:
 if v['model']!='finite_insulated_tip':continue
 for i,x in enumerate(positions):
  mm=v['m_per_m'];finite=np.cosh(mm*(L-x))/np.cosh(mm*L);semi=np.exp(-mm*x)
  meancheck.append(dict(period_s=v['period_s'],assumed_ambient_C=v['assumed_ambient_C'],sensor=f'T{i+1}',x_m=x,relative_to_finite_error=abs(finite-semi)/finite,passes_5percent=abs(finite-semi)/finite<.05))
save('mean_finite_length.csv',meancheck)
fig,axes=plt.subplots(2,5,figsize=(16,6),constrained_layout=True)
for col,rr in enumerate(r):
 t=int(rr['period_s']);ss=[v for v in sensors if int(v['period_s'])==t];x=np.array([float(v['x_m']) for v in ss]);T=np.array([float(v['mean_C']) for v in ss]);axes[0,col].plot(x,T-23.5,'ko',label='Measured mean − assumed ambient')
 for model,color in [('finite_insulated_tip','tab:blue'),('semi_infinite','tab:orange')]:
  v=next(v for v in meanrows if v['period_s']==t and v['assumed_ambient_C']==23.5 and v['model']==model);xx=np.linspace(0,.1075,200);mm=v['m_per_m'];shape=np.cosh(mm*(L-xx))/np.cosh(mm*L) if model.startswith('finite') else np.exp(-mm*xx);axes[0,col].plot(xx,(T[0]-23.5)*shape,color=color,label=model.replace('_',' '));res=[v for v in residualrows if v['period_s']==t and v['assumed_ambient_C']==23.5 and v['model']==model];axes[1,col].plot(x,[v['residual_C'] for v in res],'o-',color=color)
 axes[0,col].set(title=f'{t} s'+(' provisional' if t>=300 else ''),ylabel='Mean excess temperature (°C)');axes[1,col].axhline(0,color='gray',lw=.7);axes[1,col].set(xlabel='Position (m)',ylabel='Measured − model (°C)')
axes[0,0].legend(fontsize=6);fig.savefig(OUT/'mean_profile_comparison.png',dpi=160);plt.close(fig)
maxosc=max(v['complex_relative_error'] for v in checks if v['retained_for_spatial_fit']);bios=[v['effective_Bi_A_over_P'] for v in meanrows if v['model']=='finite_insulated_tip'];errs=[v['relative_to_finite_error'] for v in meancheck if v['x_m']<=.08]
text=f'''# Characteristic lengths and conditional validity checks

Reproduce from the repository root:

```bash
python3 python/analysis/check_characteristic_lengths.py
```

Inputs: [five-period spatial fits](../spatial_fits/README.md) and [measured sensor map](../../sensor_map/README.md). Raw data remain unchanged. The 300–500 s windows are provisional, with insufficient evidence for five post-settling cycles.

## Characteristic lengths

Use θ(x,t) = θ₀ exp(−mx) + B₀ exp(−qx) cos(ωt − q′x + φ₀) for the semi-infinite approximation, where m²=ν/κ and (q+iq′)²=(ν+iω)/κ. The first term describes the stationary mean; the second describes the settled oscillation. At x=0 the measured T1 waveform supplies the boundary; θ tends to zero far downstream. For an insulated finite tip, replace each exponential by cosh[s(L−x)]/cosh(sL), with s=m for the mean and s=q+iq′ for the oscillation; the tip condition is ∂θ/∂x(L)=0.

The curves use the positive-loss **200 s measured pilot**: κ={kap:.5g} m²/s and ν={nu:.5g} s⁻¹. This is an illustrative reference, not a pooled or final material estimate. Its mean-decay length is {1/m:.4f} m. Markers show individual-period fitted lengths with propagated conditional SDs. Squares denote provisional runs. Shading is a conditional 95% sensitivity band using independent marginal κ and ν errors; covariance and systematic uncertainties are omitted. The 100 s negative ν cannot supply a real positive-loss mean length and is not silently repaired.

![Characteristic lengths](characteristic_lengths.png)

1/m is the mean-temperature e-fold distance; 1/q is the oscillation-amplitude e-fold distance; 1/q′ is the distance accumulating one radian of lag, not a wavelength. Longer periods penetrate farther and accumulate less phase per distance. The mean length is independent of forcing period for fixed physical parameters. Period-dependent inferred heat loss is evidence to investigate, not a reason to assign a different material to each run.

## Finite-length check

For oscillations, compare the complex finite-tip transfer F=cosh[s(L−x)]/cosh(sL) with E=exp(−sx). Report |F/E−1|, amplitude change and phase change in [oscillatory_finite_length.csv](oscillatory_finite_length.csv). A **5% complex relative-error tolerance** is an explicit analysis choice, not an instructor requirement. The largest error for retained T1–T4 is {100*maxosc:.2f}%. T4 exceeds that tolerance at 300 s (6.04%), 400 s (7.75%) and 500 s (9.66%). Thus the current T1–T4 semi-infinite fits at those periods require a finite-length refit or an explicitly justified sensor/tolerance choice before final inference; do not silently drop T4 to improve agreement. This is a conditional insulated-tip check using inferred q,q′, not independent proof of the tip condition. T5 is also tabulated but was excluded from the fixed spatial fit.

The mean profile has a different penetration length and must be checked separately. [mean_finite_length.csv](mean_finite_length.csv) uses |F−E|/|F| for real m. Across the ambient sensitivity scenarios and retained positions, errors range from {100*min(errs):.2f}% to {100*max(errs):.2f}%. A small oscillatory end correction therefore does not establish that the mean is semi-infinite.

## Mean profile and transverse Biot check

Fit the measured temporal means at T1–T4 with the measured T1 mean fixed as boundary. Fit one positive m separately for finite and semi-infinite forms. Ambient 23.5 °C is a historical apparatus estimate, **not a verified contemporaneous independent room measurement**. Refit at 22 and 26 °C only as sensitivity scenarios; neither is asserted to be the actual ambient. These short-array mean fits remain provisional. Run complete_mean_lengths.py for conditional uncertainty estimates and the Module 7 comparison; a complete physical uncertainty budget is still unavailable. Their RMS residuals cannot alone establish a correct tip condition.

![Mean profiles and residuals](mean_profile_comparison.png)

For a circular rod, A/P=d/4. From m²=hP/(kA), the model-implied transverse Biot number is Bi=h(A/P)/k=m²(d/4)². Finite-mean fits give Bi between {min(bios):.3g} and {max(bios):.3g}; using radius instead gives twice these values. These are well below the conventional 0.1 screening threshold, supporting approximately uniform cross-sections **conditional on the fin model**. This is not an independent measurement of h or k, and does not test thermistor contact or sensor lag. It is a radial conclusion, separate from axial finite-length validity. No unverified literature k or measured h is invented.

[Mean fit results](mean_profile_sensitivity.csv), [mean residuals](mean_profile_residuals.csv), and [length curves](characteristic_lengths.csv) preserve the numerical calculations. The mean fit identifies h/k=m²A/P; it cannot separate conductivity k from convection h. An independent material-property/heat-loss constraint would be needed for an independent Biot check.

## What remains

The integrated comparison is generated separately by integrate_interpolated_simulation.py, with interpolation and configuration limitations documented. Keep negative 100 s heat loss, ambient uncertainty, provisional settling at 300–500 s, coordinate uncertainty and differences in feedback/sensor configuration visible in A5. These checks do not turn provisional measurements into fully qualified production records.
'''
(OUT/'README.md').write_text(text)
print(f'Max retained oscillatory error: {100*maxosc:.3f}%; effective Bi range: {min(bios):.6f}–{max(bios):.6f}')
