"""Finite-mean fits with explicit conditional uncertainty and Module 7 comparison.
No raw files are changed. Re-run after check_characteristic_lengths.py.
"""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_6/validity_checks'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def save(name,rows):
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# Fit dimensionless mu directly; L and positions may vary in each MC draw.
def fit_mu(T,x,L,ambient):
 T=np.atleast_2d(T);x=np.broadcast_to(x,T.shape);L=np.broadcast_to(np.asarray(L).reshape(-1),len(T));a=np.full(len(T),.0001);b=np.full(len(T),15.)
 def loss(mu):
  shape=np.cosh(mu[:,None]*(1-x/L[:,None]))/np.cosh(mu[:,None]);return np.sum(((T[:,0]-ambient)[:,None]*shape-(T-ambient))**2,axis=1)
 for _ in range(65):
  u=a+(b-a)/3;v=b-(b-a)/3;left=loss(u)<loss(v);b=np.where(left,v,b);a=np.where(left,a,u)
 return (a+b)/2
runs=[]
for p in [100,200]:
 v=json.loads((ROOT/f'docs/stage_4/pilot_{p}s/provenance.json').read_text());runs.append((p,v['source'],v['origin_s'],v['fit_start_s'],v['fit_end_s']))
for v in read(ROOT/'docs/stage_5/available_intervals/selection_manifest.csv'):runs.append((int(v['period_s']),v['raw_file'],float(v['phase_origin_s']),float(v['start_s']),float(v['end_s'])))
x=np.array([0,.0275,.05,.08]);L=.205;ambient=23.5;rng=np.random.default_rng(73);rows=[];provenance=[]
transport=read(ROOT/'docs/stage_6/spatial_fits/transport_results.csv')
for period,path,origin,start,end in runs:
 raw=ROOT/path;rr=[v for v in read(raw) if v['run_state']=='RUNNING' and start<=float(v['time_ms'])/1000<end];t=np.array([float(v['time_ms'])/1000 for v in rr]);Y=np.array([[float(v[f'T{i}_C']) for i in range(1,5)] for v in rr]);z=2*np.pi*(t-origin)/period;A=np.column_stack([np.ones(len(t)),np.sin(z),np.cos(z)]);T=np.linalg.lstsq(A,Y,rcond=None)[0][0];means=[]
 for k in range(5):
  mask=(t>=start+k*period)&(t<start+(k+1)*period);means.append(np.linalg.lstsq(A[mask],Y[mask],rcond=None)[0][0])
 means=np.array(means);mu=fit_mu(T,x,L,ambient)[0];m=mu/L;shape=np.cosh(mu*(1-x/L))/np.cosh(mu);pred=ambient+(T[0]-ambient)*shape;res=T-pred
 # Conditional Jacobian SE uses three nonbase residuals, one fit parameter.
 h=1e-5
 def pred_mu(v):return ambient+(T[0]-ambient)*np.cosh(v*(1-x/L))/np.cosh(v)
 J=(pred_mu(mu+h)-pred_mu(mu-h))/(2*h);se_mu=np.sqrt(np.sum(res[1:]**2)/2/np.sum(J[1:]**2))
 n=1600;ids=rng.integers(0,5,(n,5));Tm=means[ids].mean(axis=1);xm=x+rng.uniform(-np.array([0,.001,.001,.002]),np.array([0,.001,.001,.002]),(n,4));Lm=L+rng.uniform(-.001,.001,n);mus=fit_mu(Tm,xm,Lm,ambient);ms=mus/Lm;lengths=1/ms
 # Joint propagation preserves covariance between mu and L in m=mu/L.
 cov=np.cov(mus,Lm,ddof=1)[0,1];formula=np.sqrt(max(0,np.var(mus,ddof=1)/L**2+mu**2*np.var(Lm,ddof=1)/L**4-2*mu*cov/L**3));sd=ms.std(ddof=1);plot_sd=max(sd,se_mu/L)
 tr=next(v for v in transport if int(v['period_s'])==period);q=float(tr['q_per_m']);qp=float(tr['qprime_per_m']);delta=q*q-qp*qp
 am=np.sqrt(delta) if delta>0 else np.nan;ase=np.sqrt((q*float(tr['q_per_m_sd']))**2+(qp*float(tr['qprime_per_m_sd']))**2)/am if delta>0 else np.nan
 rows.append(dict(period_s=period,assumed_ambient_C=ambient,mu=mu,mu_mc_sd=mus.std(ddof=1),mu_conditional_regression_se=se_mu,L_m=L,L_bound_m=.001,m_per_m=m,m_mc_sd=sd,m_linear_joint_sd=formula,m_conditional_regression_se=se_mu/L,m_plot_error=plot_sd,mean_length_m=1/m,mean_length_plot_error_m=plot_sd/m**2,mean_length_mc_sd_m=lengths.std(ddof=1),mu_L_covariance=cov,nonbase_rms_C=np.sqrt(np.mean(res[1:]**2)),angstrom_m_per_m=am,angstrom_m_independent_marginal_se=ase,ambient22_m=fit_mu(T,x,L,22)[0]/L,ambient26_m=fit_mu(T,x,L,26)[0]/L,status='provisional settling' if period>=300 else 'pilot interval'))
 provenance.append(dict(period_s=period,source=path,start_s=start,end_s=end,sha256=hashlib.sha256(raw.read_bytes()).hexdigest()))
save('mean_length_uncertainties.csv',rows);save('mean_length_sources.csv',provenance)
# Add independently fitted mean-length points to the existing reference curves.
cur=read(OUT/'characteristic_lengths.csv');fig,ax=plt.subplots(figsize=(10,6),constrained_layout=True)
for label,color in [('Mean decay 1/m','black'),('Amplitude decay 1/q','tab:blue'),('One-radian phase length 1/q′','tab:orange')]:
 a=[v for v in cur if v['length']==label];tt=[float(v['period_s']) for v in a];ax.plot(tt,[float(v['value_m']) for v in a],color=color,label=label+' (200 s reference)');ax.fill_between(tt,[float(v['conditional_low95_m']) for v in a],[float(v['conditional_high95_m']) for v in a],color=color,alpha=.10)
for rr in rows:
 p=rr['period_s'];fmt='o' if p<300 else 's';ax.errorbar(p,rr['mean_length_m'],yerr=rr['mean_length_plot_error_m'],fmt=fmt,color='black',capsize=3)
 tr=next(v for v in transport if int(v['period_s'])==p)
 for key,color in [('q_per_m','tab:blue'),('qprime_per_m','tab:orange')]:
  v=float(tr[key]);ax.errorbar(p,1/v,yerr=float(tr[key+'_sd'])/v**2,fmt=fmt,color=color,capsize=3)
ax.axhline(L,color='tab:green',ls='--',label='Measured analysis length L = 0.205 m');ax.set(xticks=[100,200,300,400,500],xlabel='Forcing period (s)',ylabel='Characteristic length (m)',title='Independent finite-mean lengths and oscillatory spatial lengths');ax.grid(alpha=.2);ax.legend(fontsize=9);fig.savefig(OUT/'characteristic_lengths.png',dpi=170);plt.close(fig)
module7=(ROOT.parent.parent if ROOT.name == 'Part I' else ROOT.parent)/'Kadener_Wijnaendts_Module7';p7=module7/'data/module_07/phase_5/fit_parameters.csv';r7=read(p7)[0];m7=float(r7['m_per_m']);s7=float(r7['conditional_fit_se_per_m']);save('module7_reference.csv',[dict(source=str(p7),sha256=hashlib.sha256(p7.read_bytes()).hexdigest(),**r7)])
lines=['# Independent finite-mean lengths and uncertainty','','Run `python3 python/analysis/check_characteristic_lengths.py` then `python3 python/analysis/complete_mean_lengths.py` from the repository root. The second command updates the length figure.','','Fit μ=mL with the measured T1 temporal mean fixed as the base; use T1–T4 and L=0.205 m. Ambient 23.5 °C is a historical estimate, not a verified independent ambient for every run. The 22 and 26 °C fits are sensitivity scenarios, not an ambient confidence interval. Raw records and exact windows/hashes are listed in [sources](mean_length_sources.csv).','','| Period (s) | μ=mL | m (m⁻¹) | Conditional error used (m⁻¹) | 1/m (m) | Angstrom m (m⁻¹) |','|---|---:|---:|---:|---:|---|']
for v in rows:lines.append(f'| {v["period_s"]} | {v["mu"]:.4f} | {v["m_per_m"]:.4f} | ±{v["m_plot_error"]:.4f} | {v["mean_length_m"]:.4f} | '+(f'{v["angstrom_m_per_m"]:.3f} ± {v["angstrom_m_independent_marginal_se"]:.3f}' if np.isfinite(v['angstrom_m_per_m']) else 'No real positive-loss value')+' |')
lines+=['','![Updated length plot](characteristic_lengths.png)','','## Uncertainty meaning','','1600 joint cycle-bootstrap draws resample the five complete cycles and perturb x within the saved provisional bounds (0, ±1, ±1, ±2 mm) and L within ±1 mm (conservative ruler distance bound). These are uniform bounds, not Gaussian errors. Fit μ anew for each draw and calculate m=μ/L and 1/m draw by draw. This propagates μ and L together, including their induced covariance. The linear check uses Var(m)=Var(μ)/L² + μ²Var(L)/L⁴ − 2μ Cov(μ,L)/L³. Shared ruler-endpoint correlations beyond that induced fit covariance remain omitted.','','Also save a separate conditional Jacobian regression SE from nonbase residual variance (three residuals, one fitted parameter, two degrees of freedom). It treats model discrepancy as residual scatter and fixes ambient, base and geometry. Figure bars use the larger of this SE and the joint Monte Carlo SD, not their sum; this is an explicit conservative display convention, not a validated total uncertainty or a 95% confidence interval. Length bars use σ(1/m)≈σm/m². Calibration, ambient drift, contact, sensor lag and incomplete settling are not resolved by these bars. Squares identify provisional 300–500 s runs.','','Angstrom m=√(q²−q′²) is calculated independently of the mean-profile fit. Its displayed approximate SE propagates the saved q and q′ marginal errors assuming independence; their covariance is unavailable. This approximation becomes poor near zero. At 100 s q²−q′²<0, so no real positive-loss mean length is reported.','','## Module 7 comparison',f'','The saved full-length finite-rod fit in Module 7 gives m='+f'{m7:.4f} ± {s7:.4f} m⁻¹ (conditional regression SE), 1/m={1/m7:.4f} m. Its source table and hash are copied into [module7_reference.csv](module7_reference.csv). Module 7 itself labels its final 299.34 s interval provisional: the required stationarity test was not met. It therefore cannot serve as an accepted reference measurement.','', 'Compare the independent mean-fit m values above with that Module 7 result and the Angstrom column. Agreement of mean fits alone does not validate stationarity or the semi-infinite oscillatory model. The positive-loss 200 s reference used for the theoretical curves implies a substantially longer mean length than the independently fitted mean profiles; retaining both exposes disagreement rather than forcing it away.','','## Reference-pair choice and remaining limits','','The 200 s pair is retained as an illustrative reference because that pilot qualified on the retained sensor set, has positive inferred loss, and smaller conditional finite-tip corrections than the longer periods. It is not selected because all five periods agree: the 100 s negative loss and spread in ν prevent a defensible shared positive-loss pooled estimate at present. Conditional SDs omit important systematic errors, so a definitive ranking by total uncertainty is not justified. The plotted 200 s mean-length curve is predicted from oscillations; black points are separately fitted from mean temperatures.','','The finite-tip checks still limit semi-infinite interpretation at T4 for 300–500 s. No data were discarded to conceal this. The saved integrated comparison uses explicitly interpolated simulation positions; see ../integrated_comparison/interpolated_comparison_README.md. It remains an approximate matched-position comparison.','']
(OUT/'mean_lengths_README.md').write_text('\n'.join(lines))
p=OUT/'README.md';text=p.read_text();notice='\n\nUpdated Stage 6 mean-length uncertainty and Module 7 comparison: [independent mean lengths](mean_lengths_README.md). Reproduce both scripts in the order stated there; the second adds fitted 1/m points and L to the figure.\n';text=text.replace('# Characteristic lengths and conditional validity checks','# Characteristic lengths and conditional validity checks'+notice,1);p.write_text(text)
print('\n'.join(lines[6:14]))
