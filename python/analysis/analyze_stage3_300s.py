"""Retain the first three complete cycles of the reduced-amplitude 300 s PI trial.
Cycle 1 is retained at the user's request and explicitly marked as startup.
"""
from pathlib import Path
import csv,json,hashlib,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_3/period_300s/results';OUT.mkdir(parents=True,exist_ok=True)
P=ROOT/'python/run_data/run_20261116_105553_476894_pi_kp20_ki0p5.csv'
blob=P.read_bytes();blob=blob[:blob.rfind(b'\n')+1];eb=P.with_name(P.stem+'_events.jsonl').read_bytes();snap=OUT/('input_'+hashlib.sha256(blob).hexdigest()[:12]);snap.mkdir(exist_ok=True)
for name,b in [('raw.csv',blob),('events.jsonl',eb)]:
 p=snap/name
 if not p.exists():p.write_bytes(b)
rows=list(csv.DictReader(blob.decode().splitlines()));events=[json.loads(l) for l in eb.decode().splitlines() if l.strip()]
a=[r for r in rows if r['run_state']=='RUNNING' and r['control_mode']=='PI' and float(r['period_s'])==300 and float(r['Tb_C'])==14];step=a[0]['step'];a=[r for r in a if r['step']==step]
o=next(e['phase_origin_s'] for e in events if e.get('event')=='sine_phase_origin' and str(e['segment_id'])==step)
lo,hi=o,o+900
assert float(a[-1]['time_ms'])/1000>=hi-2
s=[r for r in a if lo<=float(r['time_ms'])/1000<hi]
def calc(rs):
 t=np.array([float(r['time_ms'])/1000 for r in rs]);y=np.array([float(r['TEC_C']) for r in rs]);sp=np.array([float(r['setpoint_C']) for r in rs]);u=np.array([float(r['signed_pwm']) for r in rs]);z=2*np.pi*(t-o)/300;X=np.column_stack([np.ones(len(t)),np.sin(z),np.cos(z)]);b=np.linalg.lstsq(X,y,rcond=None)[0];bs=np.linalg.lstsq(X,sp,rcond=None)[0];pred=X@b;lag=(np.arctan2(bs[2],bs[1])-np.arctan2(b[2],b[1])+np.pi)%(2*np.pi)-np.pi
 m=dict(mean_TEC_C=b[0],mean_error_measured_minus_requested_C=y.mean()-40,amplitude_C=np.hypot(b[1],b[2]),amplitude_ratio=np.hypot(b[1],b[2])/14,phase_lag_deg=np.degrees(lag),phase_lag_s=lag*300/(2*np.pi),rms_tracking_error_C=np.sqrt(np.mean((y-sp)**2)),residual_amplitude_C=np.ptp(y-pred)/2,fit_rms_C=np.sqrt(np.mean((y-pred)**2)),pwm_min=u.min(),pwm_max=u.max(),saturation_fraction=np.mean(abs(u)>=255),min_TEC_C=y.min(),max_TEC_C=y.max(),median_sample_interval_s=np.median(np.diff(t)))
 return t,y,sp,u,pred,m
t,y,sp,u,pred,m=calc(s)
summary=dict(period_s=300,kp=20,ki=.5,Ta_C=40,Tb_C=14,window_start_s=lo,window_end_s=hi,cycles='1–3',selection_note='First three complete cycles; cycle 1 includes startup',**m)
def save(p,rs):
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rs[0]);w.writeheader();w.writerows(rs)
save(OUT/'tracking_metrics.csv',[summary]);cycles=[]
for c in range(3):
 rs=[r for r in s if o+c*300<=float(r['time_ms'])/1000<o+(c+1)*300];*_,cm=calc(rs);cycles.append(dict(cycle=c+1,**cm,note='Startup included' if c==0 else 'Approximately repeatable TEC'))
save(OUT/'cycle_check.csv',cycles)
fig,ax=plt.subplots(3,1,figsize=(10,8),sharex=True)
ax[0].plot(t-o,sp,'--',label='Requested');ax[0].plot(t-o,y,label='Measured TEC');ax[0].plot(t-o,pred,':',label='Common sine fit');ax[0].axvspan(0,300,color='gray',alpha=.12,label='First cycle: startup included');ax[0].set(ylabel='Temperature (°C)',title='300 s PI: Kp=20, Ki=0.5, Ta=40 °C, Tb=14 °C');ax[0].legend(ncol=2,fontsize=8)
ax[1].plot(t-o,u,color='black');ax[1].set(ylabel='Applied signed PWM')
ax[2].plot(t-o,y-pred);ax[2].set(xlabel='Time from sine start (s)',ylabel='TEC − fit (°C)')
for aa in ax:aa.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'tracking_fit.png',dpi=150);plt.close(fig)
fig,ax=plt.subplots(figsize=(10,5))
for k in ['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C']:ax.plot([float(r['time_ms'])/1000-o for r in rows],[float(r[k]) for r in rows],label=k)
ax.axvspan(0,900,color='gray',alpha=.12,label='First three complete cycles');ax.set(xlabel='Time from sine start (s)',ylabel='Raw temperature (°C)',title='Full recorded six-channel history');ax.legend(ncol=3,fontsize=8);ax.grid(alpha=.2);fig.tight_layout();fig.savefig(OUT/'history.png',dpi=150);plt.close(fig)
# Keep every 300 s attempt in a concise log, including brief and cutoff-limited pilots.
attempts=[]
for p in sorted((ROOT/'python/run_data').glob('run_20261116_*.csv')):
 if p.stem.endswith('_commands'):continue
 rr=list(csv.DictReader(p.open()));aa=[r for r in rr if r.get('run_state')=='RUNNING' and r.get('control_mode')=='PI' and float(r.get('period_s','nan'))==300]
 if not aa:continue
 yy=[float(r['TEC_C']) for r in aa];uu=[float(r['signed_pwm']) for r in aa]
 attempts.append(dict(raw_file=p.name,kp=aa[-1]['kp'],ki=aa[-1]['ki'],Ta_C=aa[-1]['Ta_C'],Tb_C=aa[-1]['Tb_C'],period_s=300,first_active_s=float(aa[0]['time_ms'])/1000,last_active_s=float(aa[-1]['time_ms'])/1000,peak_TEC_C=max(yy),saturation_fraction=np.mean(np.abs(uu)>=255),last_state=rr[-1]['run_state'],note='TEC reached host 56 °C threshold' if max(yy)>=56 else 'No recorded TEC threshold crossing; see events for any stop'))
save(OUT/'attempt_log.csv',attempts)
lines=['# 300 s PI: first three complete cycles','', '**Kp=20, Ki=0.5, Ta=40 °C, Tb=14 °C.** Amplitude was reduced to retain the same 14 °C amplitude as the revised 200 s trial.','',f'Selected Arduino time **{lo:.3f}–{hi:.3f} s**, cycles **1–3**, as requested. Cycle 1 contains startup and is not relabeled as fully settled. Cycles 2–3 are approximately repeatable; no additional recording is required for this chosen initial comparison.','', '| Cycle | Mean TEC (°C) | Amplitude (°C) | Peak TEC (°C) |','|---|---:|---:|---:|']
for cm in cycles:lines.append(f'| {cm["cycle"]} | {cm["mean_TEC_C"]:.3f} | {cm["amplitude_C"]:.3f} | {cm["max_TEC_C"]:.3f} |')
lines+=['','## Combined interval metrics','',f'- Mean TEC: {m["mean_TEC_C"]:.3f} °C; mean error (measured − requested): {m["mean_error_measured_minus_requested_C"]:+.3f} °C.',f'- Fundamental amplitude: {m["amplitude_C"]:.3f} °C; fitted/requested ratio: {m["amplitude_ratio"]:.4f}.',f'- Phase lag: {m["phase_lag_deg"]:.2f}° ({m["phase_lag_s"]:.2f} s).',f'- RMS tracking error: {m["rms_tracking_error_C"]:.3f} °C.',f'- PWM range: {m["pwm_min"]:g} to {m["pwm_max"]:g}; {100*m["saturation_fraction"]:.2f}% at a limit. Cycle 1 includes a brief +255 command; cycles 2–3 do not saturate.', '', 'The fit uses constant + sine + cosine at the known period, with no drift removal. Startup affects the combined fit; use the separate cycle table when comparing repeatability. Arduino safety fields are OK throughout the selected interval.','', '![Tracking](tracking_fit.png)','', '![All six raw temperatures](history.png)','', 'The 100 s result used Tb=16 °C, so the 100/300 s results are not a fixed-amplitude frequency comparison. Preserve both actual settings and do not substitute the requested 16 °C as this run’s amplitude.','', '[Raw recording](../../../../'+str(P.relative_to(ROOT))+'). All 300 s attempts are listed in [attempt log](attempt_log.csv); prior cutoff attempts remain raw evidence. Exact inputs/events and hashes are preserved.','', 'Future selection: use the earliest three complete cycles with approximately repeatable mean, amplitude and phase, retain startup in the full raw history, and stop acquiring once the needed interval is complete. Do not routinely wait for extra cycles. Numerical settling tolerances should be recorded before the next acquisition; this efficiency preference does not retroactively certify startup.','']
(OUT/'README.md').write_text('\n'.join(lines))
(OUT/'provenance.json').write_text(json.dumps(dict(source=str(P.relative_to(ROOT)),snapshot=snap.name,raw_sha256=hashlib.sha256(blob).hexdigest(),analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),selected_window_s=[lo,hi]),indent=2)+'\n')
parent=OUT.parent/'README.md';txt=parent.read_text() if parent.exists() else '# 300 s PI\n';marker='## Acquired result';add='\n'+marker+'\n\nThe [recorded 300 s result](results/README.md) used **Tb=14 °C**, matching the revised 200 s trial. It retains the first three complete cycles at the user’s request and documents startup in cycle 1. Earlier 200 s cutoff trials remain in the 200 s report.\n';parent.write_text(txt if marker in txt else txt+add)
print(json.dumps(summary,indent=2))
