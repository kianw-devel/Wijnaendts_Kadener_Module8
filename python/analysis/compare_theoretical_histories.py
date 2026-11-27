"""Stage 6 theoretical-only histories and same-window experimental overlay.
Measured T1 supplies the boundary. Predictions are consistency checks, not new data.
"""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_6/temperature_histories';OUT.mkdir(parents=True,exist_ok=True)
def read(path):
 with path.open() as f:return list(csv.DictReader(f))
def save(name,rows):
 with (OUT/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# The 300 s record failed production settling; use the qualified 200 s pilot.
period=200.;meta=json.loads((ROOT/'docs/stage_4/pilot_200s/provenance.json').read_text());source=ROOT/meta['source'];start=meta['fit_start_s'];end=meta['fit_end_s'];origin=meta['origin_s']
raw=[r for r in read(source) if r['run_state']=='RUNNING' and start<=float(r['time_ms'])/1000<end];t=np.array([float(r['time_ms'])/1000 for r in raw]);Y=np.array([[float(r[f'T{i}_C']) for i in range(1,6)] for r in raw]);omega=2*np.pi/period;angle=omega*(t-origin);design=np.column_stack([np.ones(len(t)),np.sin(angle),np.cos(angle)]);coef=np.linalg.lstsq(design,Y,rcond=None)[0]
transport=next(r for r in read(ROOT/'docs/stage_6/spatial_fits/transport_results.csv') if int(r['period_s'])==200);mean=next(r for r in read(ROOT/'docs/stage_6/validity_checks/mean_length_uncertainties.csv') if int(r['period_s'])==200)
x=np.array([0,.0275,.05,.08,.1075]);L=.205;ambient=23.5;m=float(mean['m_per_m']);q=float(transport['q_per_m']);qp=float(transport['qprime_per_m']);s=q+1j*qp
H=np.cosh(s*(L-x))/np.cosh(s*L);mean_shape=np.cosh(m*(L-x))/np.cosh(m*L);predmean=ambient+(coef[0,0]-ambient)*mean_shape
# Re[(cosine coefficient - i*sine coefficient)*exp(i omega t)]
base=coef[2,0]-1j*coef[1,0];C=base*H;prediction=predmean[None,:]+np.real(np.exp(1j*angle[:,None])*C[None,:]);res=Y-prediction
assert np.max(np.abs(prediction[:,0]-design@coef[:,0]))<1e-10
metrics=[]
for i in range(5):
 observed=coef[2,i]-1j*coef[1,i];obslag=-np.angle(observed/base);predlag=-np.angle(H[i]);amp=abs(observed);predamp=abs(C[i]);ratio=(1+np.exp(-2*s*(L-x[i])))/(1+np.exp(-2*s*L))
 metrics.append(dict(sensor=f'T{i+1}',x_m=x[i],used_in_parameter_fits=i<4,measured_mean_C=coef[0,i],predicted_mean_C=predmean[i],mean_error_prediction_minus_measurement_C=predmean[i]-coef[0,i],measured_amplitude_C=amp,predicted_amplitude_C=predamp,amplitude_error_percent=100*(predamp/amp-1),measured_lag_from_T1_rad=obslag,predicted_lag_from_T1_rad=predlag,measured_time_lag_s=obslag/omega,predicted_time_lag_s=predlag/omega,rms_measured_minus_prediction_C=np.sqrt(np.mean(res[:,i]**2)),finite_tip_relative_complex_correction=abs(ratio-1)))
save('comparison_metrics.csv',metrics)
# Preserve every selected measured sample alongside clearly named predictions.
records=[]
for j,time in enumerate(t):
 r=dict(time_s=time,time_from_fit_start_s=time-start)
 for i in range(5):r.update({f'T{i+1}_measured_C':Y[j,i],f'T{i+1}_analytical_C':prediction[j,i],f'T{i+1}_residual_C':res[j,i]})
 records.append(r)
save('measured_and_analytical.csv',records)
colors=['tab:blue','tab:green','tab:red','goldenrod','tab:purple'];fig,ax=plt.subplots(figsize=(11,5),constrained_layout=True)
for i,c in enumerate(colors):ax.plot(t-start,prediction[:,i],color=c,label=f'T{i+1}, x={x[i]:.4f} m')
ax.set(xlabel='Time from selected interval start (s)',ylabel='Predicted temperature (°C)',title='Analytical finite-tip rod histories — 200 s; measured T1 boundary');ax.legend(ncol=2);ax.grid(alpha=.2);fig.savefig(OUT/'theoretical_histories.png',dpi=170);plt.close(fig)
fig,axes=plt.subplots(5,2,figsize=(13,12),constrained_layout=True)
for i,c in enumerate(colors):
 axes[i,0].plot(t-start,Y[:,i],color=c,label='Measured');axes[i,0].plot(t-start,prediction[:,i],'k--',lw=1.2,label='Analytical');axes[i,0].set(ylabel=f'T{i+1} (°C)');axes[i,1].plot(t-start,res[:,i],color=c);axes[i,1].axhline(0,color='black',lw=.7);axes[i,1].set(ylabel='Measured − analytical (°C)');axes[i,0].grid(alpha=.15);axes[i,1].grid(alpha=.15)
axes[0,0].legend();axes[0,0].set_title('200 s same-window comparison');axes[0,1].set_title('Residuals');axes[-1,0].set_xlabel('Time from selected interval start (s)');axes[-1,1].set_xlabel('Time from selected interval start (s)');fig.savefig(OUT/'experiment_theory_overlay.png',dpi=160);plt.close(fig)
provenance=dict(source=meta['source'],sha256=hashlib.sha256(source.read_bytes()).hexdigest(),fit_start_s=start,fit_end_s=end,phase_origin_s=origin,period_s=period,cycles='10–14',ambient_assumption_C=ambient,m_per_m=m,q_per_m=q,qprime_per_m=qp,analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),alignment='Original Arduino time and fitted T1 phase; no downstream realignment',comparison_type='Same-data consistency check')
(OUT/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
lines=['# Analytical histories and experiment comparison','','Reproduce: `python3 python/analysis/compare_theoretical_histories.py`.','','Use the **200 s qualified pilot**, cycles 10–14, Arduino time '+f'{start:.3f}–{end:.3f} s, from `'+meta['source']+'`. The default 300 s record did not establish the required post-settling interval. Its replacement by the qualified 200 s pilot avoids calling provisional data settled. Source hash and parameters: [provenance](provenance.json).','','## Model and boundary','','At each measured position, use the finite insulated-tip mean and complex oscillation:','',r'$$\overline T(x)=T_\infty+(a_0-T_\infty)\frac{\cosh[m(L-x)]}{\cosh(mL)},$$','',r'$$T(x,t)=\overline T(x)+\operatorname{Re}\left\{C_0\frac{\cosh[s(L-x)]}{\cosh(sL)}e^{i\omega(t-t_0)}\right\},\qquad s=q+iq^\prime.$$','','Measured T1 supplies a₀ and C₀. Use the fitted T1 phase on the original Arduino time axis; do not shift individual downstream traces to improve agreement. The derivative vanishes at the insulated tip. Finite-tip oscillations are used for all five positions consistently, including T5 beyond the retained T1–T4 parameter-fit array.','','Parameters: '+f'm={m:.4f} m⁻¹ from the independent finite-mean fit; q={q:.4f} m⁻¹ and q′={qp:.4f} m⁻¹ from oscillatory spatial fits; L=0.205 m. Ambient 23.5 °C remains an assumption. These independently fitted mean and oscillatory parameters do not satisfy one shared m²=q²−q′² exactly. Keeping them separate exposes that mismatch; this is an empirical two-part reconstruction, not validation of one fully consistent parameter pair.','','![Theoretical histories](theoretical_histories.png)','','![Measurements and predictions](experiment_theory_overlay.png)','','## Quantitative comparison','','| Sensor | Mean measured / predicted (°C) | Amplitude measured / predicted (°C) | Lag measured / predicted (s) | RMS residual (°C) |','|---|---:|---:|---:|---:|']
for v in metrics:lines.append(f'| {v["sensor"]} | {v["measured_mean_C"]:.3f} / {v["predicted_mean_C"]:.3f} | {v["measured_amplitude_C"]:.3f} / {v["predicted_amplitude_C"]:.3f} | {v["measured_time_lag_s"]:.2f} / {v["predicted_time_lag_s"]:.2f} | {v["rms_measured_minus_prediction_C"]:.3f} |')
lines+=['','The model reproduces attenuation and increasing downstream delay. T1 agreement is imposed by the fitted boundary and is not independent evidence. T2–T4 also contributed to fitting q, q′ and m, so their agreement is a consistency check. T5 did not contribute to these spatial fits; its comparison tests extrapolation within the same recorded interval, subject to contact and position errors.','','A meaningful discrepancy is the downstream mean-profile residual and the difference between mean-derived m and oscillation-derived m. Finite-tip corrections also change amplitude and phase from the original semi-infinite regression; the finite histories are not a nonlinear refit. Inspect the saved residuals rather than interpreting a smooth curve as exact agreement. Conditional parameter errors, geometry uncertainty, ambient uncertainty and model bias are discussed in [mean-length notes](../validity_checks/mean_lengths_README.md). No total prediction confidence bands are claimed.','','## Physical interpretation','','In the semi-infinite limit, the mean excess and oscillation amplitude each fall by e over 1/m and 1/q respectively; phase accumulates one radian over 1/q′, corresponding to a delay 1/ω. The finite tip modifies these exact spatial ratios. Mean decay is independent of drive period for fixed material and heat-loss parameters; longer drive periods penetrate farther. In this 200 s run the measured T1-to-T4 lag exceeds one radian, while amplitude remains measurable. A phase lag becomes a time lag through Δt=Δφ/ω. T1, not the commanded setpoint or embedded TEC thermistor, is the rod boundary.','','## Remaining integrated comparison','','This completes the theoretical-only and experiment–theory displays. A matched numerical coupled TEC–rod simulation must still be added at the same 200 s period, measured positions and closest available settings. Existing 100 s simulator exports cannot be presented as a matched 200 s simulation. The integrated simulation alignment must use requested-setpoint phase, keeping any model rod-boundary tracking error visible. Analytical predictions and simulated data remain labeled separately from measurements.','']
(OUT/'README.md').write_text('\n'.join(lines)+'\n');print('\n'.join(lines[24:35]))
