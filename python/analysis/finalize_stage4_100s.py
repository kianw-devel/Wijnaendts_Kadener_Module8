"""Save the first five-cycle interval following the documented settling pass."""
from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_4/pilot_100s';OUT.mkdir(parents=True,exist_ok=True)
P=ROOT/'python/run_data/run_20261118_111709_981919_pi_kp20_ki0p5.csv'
blob=P.read_bytes();blob=blob[:blob.rfind(b'\n')+1];digest=hashlib.sha256(blob).hexdigest();snap=OUT/('input_'+digest[:12]);snap.mkdir(exist_ok=True)
if not (snap/'raw.csv').exists():(snap/'raw.csv').write_bytes(blob)
eb=P.with_name(P.stem+'_events.jsonl').read_bytes();(snap/'events.jsonl').write_bytes(eb)
r=[v for v in csv.DictReader(blob.decode().splitlines()) if v['run_state']=='RUNNING' and v['step']=='2'];t=np.array([float(v['time_ms'])/1000 for v in r]);o=47.06;period=100.;n=int((t[-1]-o)/period);channels=['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C'];data={ch:np.array([float(v[ch]) for v in r]) for ch in channels}
def fit(mask,y):
 z=2*np.pi*(t[mask]-o)/period;A=np.column_stack([np.ones(sum(mask)),np.sin(z),np.cos(z)]);b=np.linalg.lstsq(A,y[mask],rcond=None)[0];pred=A@b;res=y[mask]-pred
 return dict(mean_C=b[0],amplitude_C=np.hypot(*b[1:]),phase_rad=np.arctan2(b[2],b[1]),residual_rms_C=np.sqrt(np.mean(res**2)),residual_amplitude_C=np.ptp(res)/2),pred,res
cycles=[];checks=[];by={}
for ch in channels:
 by[ch]=[]
 for k in range(n):
  mask=(t>=o+k*period)&(t<o+(k+1)*period);m,_,_=fit(mask,data[ch]);by[ch].append(m);cycles.append(dict(channel=ch,cycle=k+1,**m))
  if k:
   prev=by[ch][k-1];dm=abs(m['mean_C']-prev['mean_C']);da=abs(m['amplitude_C']-prev['amplitude_C'])/prev['amplitude_C'];dp=abs((m['phase_rad']-prev['phase_rad']+np.pi)%(2*np.pi)-np.pi);checks.append(dict(channel=ch,cycle=k+1,mean_change_C=dm,relative_amplitude_change=da,phase_change_rad=dp,passed=dm<=.1 and da<=.05 and dp<=.05))
# Use the previously agreed earliest retained window, rather than choosing a later prettier window.
lo,hi=o+1000,o+1500;mask=(t>=lo)&(t<hi);assert t[-1]>=hi and max(np.diff(t[mask]))<5
fig,ax=plt.subplots(6,2,sharex=True,figsize=(12,13),constrained_layout=True);summary=[]
for j,ch in enumerate(channels):
 m,pred,res=fit(mask,data[ch]);cm=by[ch][10:15];ph=np.unwrap([v['phase_rad'] for v in cm]);m.update(mean_cycle_sd_C=np.std([v['mean_C'] for v in cm],ddof=1),amplitude_cycle_sd_C=np.std([v['amplitude_C'] for v in cm],ddof=1),phase_cycle_sd_rad=np.std(ph,ddof=1),amplitude_to_residual_ratio=m['amplitude_C']/m['residual_rms_C'],retained_for_primary_spatial_fit=ch in ['T1_C','T2_C','T3_C','T4_C']);summary.append(dict(channel=ch,**m));ax[j,0].plot(t[mask]-lo,data[ch][mask],label=ch,lw=1);ax[j,0].plot(t[mask]-lo,pred,'--',lw=1);ax[j,0].set_ylabel(ch+' (°C)');ax[j,1].plot(t[mask]-lo,res,lw=1);ax[j,1].set_ylabel('Residual (°C)')
ax[-1,0].set_xlabel('Time from fit start (s)');ax[-1,1].set_xlabel('Time from fit start (s)');fig.suptitle('100 s PI pilot: measured cycles 11–15');fig.savefig(OUT/'sensor_fits.png',dpi=140);plt.close(fig)
rod=summary[1:];positions=np.array([0,.0275,.05,.08,.1075]);phase=np.unwrap([v['phase_rad'] for v in rod]);lag=phase[0]-phase
fig,ax=plt.subplots(1,2,figsize=(10,4),constrained_layout=True)
for i,m in enumerate(rod):
 color='tab:gray' if i==4 else 'tab:blue';ax[0].errorbar(positions[i],m['amplitude_C'],yerr=m['amplitude_cycle_sd_C'],fmt='o',color=color);ax[1].errorbar(positions[i],lag[i],yerr=np.hypot(m['phase_cycle_sd_rad'],rod[0]['phase_cycle_sd_rad']) if i else 0,fmt='o',color=color)
 ax[0].annotate('T'+str(i+1),(positions[i],m['amplitude_C']));ax[1].annotate('T'+str(i+1),(positions[i],lag[i]))
ax[0].set_yscale('log');ax[0].set(xlabel='Position from T1 (m)',ylabel='Amplitude (°C)');ax[1].set(xlabel='Position from T1 (m)',ylabel='Lag from T1 (rad)');fig.savefig(OUT/'spatial_pilot.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(10,4),constrained_layout=True)
for ch in channels:ax.plot(t,data[ch],label=ch,lw=.8)
ax.axvspan(lo,hi,color='green',alpha=.15,label='Retained cycles 11–15');ax.set(xlabel='Arduino time (s)',ylabel='Temperature (°C)');ax.legend(ncol=4);fig.savefig(OUT/'history.png',dpi=150);plt.close(fig)
for name,rr in [('sensor_metrics.csv',summary),('cycle_fits.csv',cycles),('settling_checks.csv',checks)]:
 with (OUT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
(OUT/'provenance.json').write_text(json.dumps(dict(source=str(P.relative_to(ROOT)),snapshot=str(snap.relative_to(OUT)),sha256=digest,origin_s=o,fit_start_s=lo,fit_end_s=hi,cycles='11–15',complete_cycles_available=n,analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
lines=['# S18.9: 100 s measured pilot','','PI: Ta=40 °C, Tb=14 °C, Kp=20 PWM/°C, Ki=0.5 PWM/(°C s). Fit cycles **11–15**, Arduino **1047.060–1547.060 s**, after consecutive settling comparisons 9 and 10. Additional cycles remain in the snapshot; they were not used to select a prettier fit.','','Working criteria: successive-cycle mean change ≤0.10 °C, amplitude change ≤5%, phase change ≤0.05 rad for two consecutive comparisons, with amplitude/residual-RMS ≥5 and residual inspection. These practical criteria were proposed before this run but are not instructor-specified. Retained T1–T4 meet the cycle-change tests throughout cycles 11–15. T5 misses the mean-change test at cycle 14 (0.105 °C); retain it as exploratory rather than claiming a full five-cycle pass.','','| Sensor | Mean (°C) | Amplitude (°C) | Cycle amplitude SD (°C) | Lag from T1 (rad) | Residual RMS (°C) |','|---|---:|---:|---:|---:|---:|']
for i,m in enumerate(rod):lines.append(f'| T{i+1} | {m["mean_C"]:.3f} | {m["amplitude_C"]:.3f} | {m["amplitude_cycle_sd_C"]:.3f} | {lag[i]:.3f} | {m["residual_rms_C"]:.3f} |')
lines+=['','Error bars show sample SD across five single-cycle fits, not total uncertainty or independent-sample standard error. They represent observed repeatability; systematic calibration/contact errors, ambient drift, correlated residuals and position errors remain. Full cycle means/phases and residuals are saved to test the chosen tolerances against observed variation rather than treating 0.10 °C as a universal physical limit.','','![History](history.png)','','![Per-sensor fits and residuals](sensor_fits.png)','','![Spatial amplitudes and phases](spatial_pilot.png)','',f'For retained T1–T4, B4/B1={rod[3]["amplitude_C"]/rod[0]["amplitude_C"]:.3f} and lag={lag[3]:.3f} rad. Compare with planning targets 1/e≈0.368 and 0.5–2 rad; these are planning targets, not fit constraints. T1–T3 alone may provide a more balanced primary span. Confirm with the 200 s pilot before changing positions.','','The repaired T3 trace no longer shows the large disturbances seen in the historical pilot. The raw record and extra cycles remain unchanged. This is pilot evidence; no final diffusivity or heat-loss coefficient is inferred here.','']
(OUT/'README.md').write_text('\n'.join(lines));print('\n'.join(lines[6:15]));print('available cycles',n,'ratioT4',rod[3]['amplitude_C']/rod[0]['amplitude_C'],'lagT4',lag[3])
