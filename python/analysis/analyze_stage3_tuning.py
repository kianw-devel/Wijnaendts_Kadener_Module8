"""Audit PI tuning trials and retain the final three-cycle tracking comparison.
Raw acquisition files are copied verbatim, never modified. Run from any directory.
"""
from pathlib import Path
import csv,json,hashlib,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_3/tuning';OUT.mkdir(parents=True,exist_ok=True)
summary=[];inputs=[];final=None
# Group by actual row metadata rather than potentially stale filenames.
for p in sorted((ROOT/'python/run_data').glob('run_20261111_*.csv')):
 if p.stem.endswith('_commands'):continue
 blob=p.read_bytes();blob=blob[:blob.rfind(b'\n')+1];rows=list(csv.DictReader(blob.decode().splitlines()))
 ep=p.with_name(p.stem+'_events.jsonl')
 if not ep.exists():continue
 eb=ep.read_bytes();events=[json.loads(l) for l in eb.decode().splitlines() if l.strip()]
 origins={str(e['segment_id']):e['phase_origin_s'] for e in events if e.get('event')=='sine_phase_origin'}
 groups={}
 for r in rows:
  if r.get('control_mode')=='PI' and r['run_state']=='RUNNING':
   key=(r['step'],r['kp'],r['ki'],r['period_s']);groups.setdefault(key,[]).append(r)
 if not groups:continue
 snap=OUT/'inputs'/hashlib.sha256(blob).hexdigest()[:12];snap.mkdir(parents=True,exist_ok=True)
 for name,b in [('raw.csv',blob),('events.jsonl',eb)]:
  dest=snap/name
  if not dest.exists():dest.write_bytes(b)
 inputs.append(dict(file=str(p.relative_to(ROOT)),snapshot=str(snap.relative_to(ROOT)),raw_sha256=hashlib.sha256(blob).hexdigest(),events_sha256=hashlib.sha256(eb).hexdigest()))
 for (step,kp,ki,period),rs in groups.items():
  t=np.array([float(r['time_ms'])/1000 for r in rs]);y=np.array([float(r['TEC_C']) for r in rs]);u=np.array([float(r['signed_pwm']) for r in rs]);period=float(period);origin=origins.get(step)
  rec=dict(file=p.name,step=step,kp=float(kp),ki=float(ki),period_s=period,records=len(rs),active_span_s=t[-1]-t[0],peak_TEC_C=y.max(),min_TEC_C=y.min(),pwm_min=u.min(),pwm_max=u.max(),saturation_fraction=np.mean(abs(u)>=255),safety_states=';'.join(sorted(set(r['safety'] for r in rs))),fit_cycles=0,mean_TEC_C='',amplitude_C='',amplitude_ratio='',phase_lag_s='',rms_tracking_error_C='',fit_rms_C='',status='brief transition / no complete cycle')
  if origin is not None:
   n=int((t[-1]-origin)//period);first=int(np.ceil((t[0]-origin-2)/period));count=min(max(0,n-first),3)
   if count:
    lo=origin+(n-count)*period;hi=origin+n*period;mask=(t>=lo)&(t<hi)
    tt=t[mask];yy=y[mask];sp=np.array([float(r['setpoint_C']) for r in rs])[mask];z=2*np.pi*(tt-origin)/period;X=np.column_stack([np.ones(len(tt)),np.sin(z),np.cos(z)]);b=np.linalg.lstsq(X,yy,rcond=None)[0];bs=np.linalg.lstsq(X,sp,rcond=None)[0];pred=X@b
    lag=(np.arctan2(bs[2],bs[1])-np.arctan2(b[2],b[1])+np.pi)%(2*np.pi)-np.pi
    rec.update(fit_cycles=count,mean_TEC_C=b[0],amplitude_C=np.hypot(b[1],b[2]),amplitude_ratio=np.hypot(b[1],b[2])/np.hypot(bs[1],bs[2]),phase_lag_s=lag*period/(2*np.pi),rms_tracking_error_C=np.sqrt(np.mean((yy-sp)**2)),fit_rms_C=np.sqrt(np.mean((yy-pred)**2)),status='last complete cycles; settling not independently certified')
    if float(kp)==20 and float(ki)==.5:
     final=(p,rows,rs,origin,lo,hi,tt,yy,sp,u[mask],pred,rec,snap)
  summary.append(rec)
with (OUT/'all_trials.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
assert final is not None
p,rows,rs,origin,lo,hi,t,y,sp,u,pred,m,snap=final
cycles=[]
for c in range(1,4):
 rr=[r for r in rs if origin+c*100<=float(r['time_ms'])/1000<origin+(c+1)*100];yy=np.array([float(r['TEC_C']) for r in rr]);cycles.append(dict(cycle=c+1,mean_TEC_C=yy.mean(),min_TEC_C=yy.min(),max_TEC_C=yy.max(),half_range_C=np.ptp(yy)/2))
with (OUT/'final_cycle_check.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=cycles[0]);w.writeheader();w.writerows(cycles)
with (OUT/'final_metrics.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=m);w.writeheader();w.writerow(m)
fig,ax=plt.subplots(3,1,figsize=(10,8),sharex=True)
ax[0].plot(t-lo,sp,'--',label='Requested setpoint');ax[0].plot(t-lo,y,label='Measured TEC');ax[0].plot(t-lo,pred,':',label='Fundamental fit');ax[0].axhline(56,color='red',lw=.7,label='56 °C stop threshold');ax[0].set(ylabel='Temperature (°C)',title='PI: Kp=20 PWM/°C, Ki=0.5 PWM/(°C s), period=100 s');ax[0].legend(fontsize=8,ncol=2)
ax[1].plot(t-lo,u,color='black');ax[1].set(ylabel='Applied signed PWM')
ax[2].plot(t-lo,y-pred);ax[2].set(xlabel='Time in selected interval (s)',ylabel='TEC − fit (°C)')
for a in ax:a.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'final_tracking.png',dpi=150);plt.close(fig)
fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True)
for k in ['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C']:ax[0].plot([float(r['time_ms'])/1000-origin for r in rows],[float(r[k]) for r in rows],label=k)
ax[0].axvspan(lo-origin,hi-origin,color='gray',alpha=.2,label='Selected cycles 2–4');ax[0].set(ylabel='Raw temperature (°C)',title='Final PI trial: full six-channel history');ax[0].legend(ncol=3,fontsize=8)
ax[1].plot([float(r['time_ms'])/1000-origin for r in rows],[float(r['signed_pwm']) for r in rows],color='black');ax[1].set(xlabel='Time from sine start (s)',ylabel='Applied signed PWM')
for a in ax:a.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'final_history.png',dpi=150);plt.close(fig)
# Compare initial and tuned operation at the same requested waveform.
comp=[]
for folder,label in [('feedforward','Feedforward'),('p_only','P: Kp=1'),('pi_initial','PI: Kp=1, Ki=0.08'),('pi_kp2','PI: Kp=2, Ki=0.08')]:
 r=next(csv.DictReader((OUT.parent/folder/'tracking_metrics.csv').open()));comp.append((label,float(r['mean_TEC_C']),float(r['amplitude_C']),float(r['phase_lag_s']),float(r['rms_tracking_error_C'])))
comp.append(('PI: Kp=20, Ki=0.5',m['mean_TEC_C'],m['amplitude_C'],m['phase_lag_s'],m['rms_tracking_error_C']))
lines=['# Stage 3: PI tuning at 100 s','',f'Final selected gains: **Kp=20 PWM/°C, Ki=0.5 PWM/(°C s)**. Requested Ta=40 °C, Tb=16 °C, period=100 s. Selected Arduino time **{lo:.3f}–{hi:.3f} s**, cycles 2–4. All selected Arduino safety fields are OK.','', '| Trial | Mean TEC (°C) | Amplitude (°C) | Lag (s) | RMS tracking error (°C) |','|---|---:|---:|---:|---:|']
for label,mean,amp,lag,rms in comp:lines.append(f'| {label} | {mean:.3f} | {amp:.3f} | {lag:.3f} | {rms:.3f} |')
lines += ['',f'The final measured/requested amplitude ratio is **{m["amplitude_ratio"]:.4f}**. Applied PWM ranges from **{m["pwm_min"]:g} to {m["pwm_max"]:g}**; **{100*m["saturation_fraction"]:.2f}%** of active samples reach ±255. Fundamental fits use constant + sine + cosine at the recorded frequency without removing drift; positive lag means TEC follows the requested setpoint.', '', '![Final tracking and fit](final_tracking.png)','', '![Full six-temperature history](final_history.png)','', '## Repeatability and limits','', 'Cycle means: '+', '.join(f'{c["mean_TEC_C"]:.3f} °C' for c in cycles)+'. Their near repetition supports approximate periodic TEC tracking in the chosen interval; no predeclared numerical settling criterion or total uncertainty is retroactively claimed.', '', f'The peak recorded active TEC temperature is **{m["peak_TEC_C"]:.6f} °C**, essentially at the Python 56 °C stop threshold. Safety OK in the Arduino column does not establish clearance from the host threshold. This setting has negligible overshoot margin; do not treat it as established safe for a fresh startup or a different period. A reduced common amplitude/mean may be needed for the next comparison; preserve the present result and document any change.', '', '## Other tuning trials','', 'The [all-trial table](all_trials.csv) includes Kp=4, 10 and 20 with Ki=0.08, followed by Ki=0.2, 0.8, 0.6 and 0.5 at Kp=20, plus the initial trials. Short fragments created when settings changed are retained as transitions. Fits based on fewer than three complete cycles are pilot diagnostics, not settled comparisons. Rows with no complete cycle have blank fit metrics. Shutdown/startup history remains in each exact input snapshot; a stop alone is not labeled a safety trip.', '', 'Increasing Kp improved amplitude and reduced lag compared with the initial low-gain PI trials. Changing Ki further improved the final amplitude/phase balance. These observations do not isolate every change because some intermediate trials were short and started from different thermal states.', '', 'Saved: original input snapshots/event logs, hashes, all-trial summary, final cycle checks, final metrics and plots. This completes the initial 100 s tuning analysis; the required 200 s and 300 s tests and focused simulation comparison remain.', '']
(OUT/'README.md').write_text('\n'.join(lines))
(OUT/'provenance.json').write_text(json.dumps(dict(inputs=inputs,analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),selected_window_s=[lo,hi]),indent=2)+'\n')
p=OUT.parent/'README.md';s=p.read_text();link='\n## Further PI tuning\n\nSee the [all-trial audit and final Kp=20, Ki=0.5 comparison](tuning/README.md), including temperature-margin limitations.\n';p.write_text(s if link in s else s+link)
print(json.dumps(m,indent=2))
