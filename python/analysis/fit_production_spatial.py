"""Provisional Angstrom spatial inference with cycle resampling and window checks."""
from pathlib import Path
import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_6/spatial_fits';OUT.mkdir(parents=True,exist_ok=True)
def read(p):return list(csv.DictReader(p.open()))
runs=[]
for period in [100,200]:
 folder=ROOT/f'docs/stage_4/pilot_{period}s';m=json.loads((folder/'provenance.json').read_text());runs.append((period,ROOT/m['source'],m['origin_s'],m['fit_start_s'],m['fit_end_s']))
for m in read(ROOT/'docs/stage_5/available_intervals/selection_manifest.csv'):runs.append((int(m['period_s']),ROOT/m['raw_file'],float(m['phase_origin_s']),float(m['start_s']),float(m['end_s'])))
# Use one fixed sensor set chosen from the pilots; keep T5 in saved raw data.
x=np.array([0,.0275,.05,.08]);bounds=np.array([0,.001,.001,.002]);rng=np.random.default_rng(39);results=[];sensorrows=[]
fig,ax=plt.subplots(2,5,figsize=(17,7),constrained_layout=True)
def temporal(t,Y,period,origin,drift=False):
 z=2*np.pi*(t-origin)/period;A=np.column_stack([np.ones(len(t)),np.sin(z),np.cos(z)])
 if drift:A=np.column_stack([A,(t-t.mean())/period])
 b=np.linalg.lstsq(A,Y,rcond=None)[0];return b,np.hypot(b[1],b[2]),np.unwrap(np.arctan2(b[2],b[1]))
def spatial(B,phase,xx,period):
 q=-np.polyfit(xx,np.log(B),1)[0];qp=-np.polyfit(xx,phase,1)[0];kap=(2*np.pi/period)/(2*q*qp);nu=kap*(q*q-qp*qp);return np.array([q,qp,kap,nu])
for col,(period,p,o,lo,hi) in enumerate(runs):
 rr=[v for v in read(p) if v.get('run_state')=='RUNNING' and lo<=float(v['time_ms'])/1000<hi];t=np.array([float(v['time_ms'])/1000 for v in rr]);Y=np.array([[float(v[f'T{i}_C']) for i in range(1,5)] for v in rr]);b,B,phase=temporal(t,Y,period,o);v=spatial(B,phase,x,period)
 cycleB=[];cycleP=[];cycleMean=[]
 for k in range(5):
  mask=(t>=lo+k*period)&(t<lo+(k+1)*period);bc,bb,pp=temporal(t[mask],Y[mask],period,o);cycleB.append(bb);cycleP.append(pp);cycleMean.append(bc[0])
 cycleB=np.array(cycleB);cycleP=np.array(cycleP);cycleP=phase+np.angle(np.exp(1j*(cycleP-phase)))
 samples=[]
 for _ in range(1500):
  ids=rng.integers(0,5,5);xx=x+rng.uniform(-bounds,bounds);samples.append(spatial(cycleB[ids].mean(axis=0),cycleP[ids].mean(axis=0),xx,period))
 samples=np.array(samples);sd=samples.std(axis=0,ddof=1);low,high=np.percentile(samples,[2.5,97.5],axis=0)
 tail=t>=lo+2*period;_,Bt,Pt=temporal(t[tail],Y[tail],period,o);vt=spatial(Bt,Pt,x,period);_,Bd,Pd=temporal(t,Y,period,o,True);vd=spatial(Bd,Pd,x,period)
 row=dict(period_s=period,start_s=lo,end_s=hi,status='pilot-qualified with documented limits' if period<300 else 'provisional: five postsettling cycles not established')
 for i,name in enumerate(['q_per_m','qprime_per_m','kappa_m2_s','nu_per_s']):row.update({name:v[i],name+'_sd':sd[i],name+'_low95':low[i],name+'_high95':high[i],name+'_last3':vt[i],name+'_with_drift':vd[i]})
 row['q_log_amplitude_rms']=np.sqrt(np.mean((np.log(B)-np.polyval(np.polyfit(x,np.log(B),1),x))**2));row['phase_spatial_rms_rad']=np.sqrt(np.mean((phase-np.polyval(np.polyfit(x,phase,1),x))**2));row['max_mean_change_across_window_C']=np.ptp(cycleMean,axis=0).max();results.append(row)
 for j in range(4):sensorrows.append(dict(period_s=period,sensor='T'+str(j+1),x_m=x[j],mean_C=b[0,j],amplitude_C=B[j],phase_rad=phase[j],lag_from_T1_rad=phase[0]-phase[j],log_amplitude_residual=np.log(B[j])-np.polyval(np.polyfit(x,np.log(B),1),x[j]),phase_residual_rad=phase[j]-np.polyval(np.polyfit(x,phase,1),x[j])))
 ax[0,col].errorbar(x,B,yerr=cycleB.std(axis=0,ddof=1),fmt='o');grid=np.linspace(0,.08,100);ax[0,col].plot(grid,np.exp(np.polyval(np.polyfit(x,np.log(B),1),grid)));ax[0,col].set_yscale('log');ax[0,col].set_title(f'{period} s'+(' provisional' if period>=300 else ''));ax[0,col].set_ylabel('Amplitude (°C)');ax[1,col].errorbar(x,phase[0]-phase,yerr=cycleP.std(axis=0,ddof=1),fmt='o');ax[1,col].plot(grid,v[1]*grid);ax[1,col].set(xlabel='Position (m)',ylabel='Lag from T1 (rad)')
fig.savefig(OUT/'spatial_fits.png',dpi=160);plt.close(fig)
for name,rows in [('transport_results.csv',results),('sensor_spatial_residuals.csv',sensorrows)]:
 with (OUT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
lines=['# Provisional five-period spatial fits','','Use fixed pilot-selected T1–T4 at x=0, 0.0275, 0.0500, 0.0800 m. Fit each measured channel to a constant plus sine and cosine. Fit ln(amplitude) and unwrapped phase versus position with free intercepts; their negative slopes give q and q′. T1 supplies the measured boundary. No fabricated or simulated samples enter these fits.','','κ=ω/(2qq′); ν=κ(q²−q′²). Positive-loss semi-infinite theory requires q>q′. Negative inferred ν is retained as evidence of disagreement, not clipped to zero.','','| Period (s) | q (m⁻¹) | q′ (m⁻¹) | κ (m²/s) | ν (s⁻¹) |','|---|---:|---:|---:|---:|']
for r in results:lines.append(f'| {r["period_s"]} | {r["q_per_m"]:.3f} ± {r["q_per_m_sd"]:.3f} | {r["qprime_per_m"]:.3f} ± {r["qprime_per_m_sd"]:.3f} | {r["kappa_m2_s"]:.3g} ± {r["kappa_m2_s_sd"]:.1g} | {r["nu_per_s"]:.3g} ± {r["nu_per_s_sd"]:.1g} |')
lines+=['','![Spatial fits](spatial_fits.png)','','## Uncertainty and sensitivity','','Quoted ± values are conditional Monte Carlo SDs: resample five complete cycles jointly across sensors, and perturb position coordinates uniformly within provisional map bounds (0, ±1, ±1, ±2 mm). This simplified coordinate model ignores shared-endpoint correlations and is not a complete physical uncertainty budget. Five cycles provide weak resampling statistics; nonstationary drift is not random noise. Calibration, contact, ambient drift, finite-tip bias and model inadequacy are not included in those SDs. CSV also reports conditional percentile ranges.','','`transport_results.csv` compares the full five-cycle fit with the last three cycles and a five-cycle fit including a linear temporal drift term. Last-three fits are sensitivity checks, not replacements meeting the five-cycle requirement. Material shifts larger than quoted SD demonstrate uncertainty not captured by repeatability alone.','','| Period (s) | κ shift using last 3 (%) | κ shift with drift (%) | ν: full / last 3 / drift (s⁻¹) |','|---|---:|---:|---|']
for r in results:lines.append(f'| {r["period_s"]} | {100*(r["kappa_m2_s_last3"]/r["kappa_m2_s"]-1):.2f} | {100*(r["kappa_m2_s_with_drift"]/r["kappa_m2_s"]-1):.2f} | {r["nu_per_s"]:.4g} / {r["nu_per_s_last3"]:.4g} / {r["nu_per_s_with_drift"]:.4g} |')
lines+=['','## Interpretation limits','','The 300/400/500 s selections remain provisional because they lack the required five cycles after demonstrated settling. Keep this limitation in A5. All results also assume a semi-infinite, one-dimensional rod with uniform properties and linear side loss. A finite-length check, transverse Biot check, mean-profile comparison and matched Stage 6 model comparison remain necessary before selecting a final transport estimate or identifying a definitive worst period. Saved spatial residuals support that later validity assessment. This analysis does not claim final A5 completion.','','Sources and exact windows are linked in the [Stage 4 pilots](../../stage_4/README.md) and [Stage 5 selections](../../stage_5/available_intervals/README.md).','']
(OUT/'README.md').write_text('\n'.join(lines));print('\n'.join(lines[6:13]))
