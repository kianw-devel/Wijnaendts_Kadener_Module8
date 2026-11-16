"""Analyze the reduced-amplitude positive-only trial; never edit acquisition files."""
from pathlib import Path
import csv, json, hashlib, os
os.environ.setdefault('MPLCONFIGDIR', '/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'docs/stage_2'
DATA = OUT/'analysis_output'
FIG = OUT/'figures'
RAW = ROOT/'python/run_data/run_20261111_100557_752321_heating_only pwm sine_kp1_ki0p08.csv'
# Freeze complete lines so later live acquisition cannot change the analyzed input.
blob = RAW.read_bytes(); blob = blob[:blob.rfind(b'\n')+1]
snap = DATA/('positive_settled_snapshot_'+hashlib.sha256(blob).hexdigest()[:12])
snap.mkdir(exist_ok=True)
for name, content in [('raw.csv', blob), ('events.jsonl', RAW.with_name(RAW.stem+'_events.jsonl').read_bytes())]:
    p = snap/name
    if not p.exists(): p.write_bytes(content)
rows = list(csv.DictReader(blob.decode().splitlines()))
events = [json.loads(l) for l in (snap/'events.jsonl').read_text().splitlines()]
origin = next(e['phase_origin_s'] for e in events if e.get('event') == 'sine_phase_origin')
active = [r for r in rows if r['control_mode']=='RAW_HEAT' and r['run_state']=='RUNNING' and r['step']=='3']
end = float(active[-1]['time_ms'])/1000
complete = int((end-origin)//100)
lo, hi = origin+(complete-2)*100, origin+complete*100
selected = [r for r in active if lo <= float(r['time_ms'])/1000 < hi]
def fit(rs):
    t = np.array([float(r['time_ms'])/1000 for r in rs]); z=t-t[0]; w=2*np.pi/100
    X=np.column_stack([np.ones(len(t)),z-z.mean(),np.sin(w*z),np.cos(w*z)])
    y=np.array([float(r['TEC_C']) for r in rs]); u=np.array([float(r['signed_pwm']) for r in rs])
    b=np.linalg.lstsq(X,y,rcond=None)[0]; bu=np.linalg.lstsq(X,u,rcond=None)[0]
    lag=(np.arctan2(bu[3],bu[2])-np.arctan2(b[3],b[2])+np.pi)%(2*np.pi)-np.pi
    return t,y,u,X@b,dict(mean_C=b[0],amplitude_C=np.hypot(b[2],b[3]),lag_rad=lag,rms_C=np.sqrt(np.mean((y-X@b)**2)),drift_C_per_min=b[1]*60)
t,y,u,pred,m=fit(selected)
# Compare the same 100 s baseline window used by the existing Stage 2 analysis.
bm=next(r for r in csv.DictReader((DATA/'tec_metrics.csv').open()) if float(r['period_s'])==100)
br=list(csv.DictReader((ROOT/'python/run_data/run_20261109_111119_352877_manual_kp1_ki0p08.csv').open()))
base=[r for r in br if float(bm['window_start_arduino_s'])<=float(r['time_ms'])/1000<=float(bm['window_end_arduino_s'])]
bt,by,bu,bpred,bmet=fit(base)
metrics=[]
for label,ua,ub,d in [('zero_centered',0,50,bmet),('positive_only',30,10,m)]:
    metrics.append(dict(run=label,ua_pwm=ua,ub_pwm=ub,period_s=100,**d,amplitude_per_PWM=d['amplitude_C']/ub,relative_rms=d['rms_C']/d['amplitude_C']))
with (DATA/'positive_only_settled_comparison.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=metrics[0]);writer.writeheader();writer.writerows(metrics)
cycles=[]
for n in range(complete):
    rs=[r for r in active if origin+n*100<=float(r['time_ms'])/1000<origin+(n+1)*100]
    yy=np.array([float(r['TEC_C']) for r in rs]);cycles.append(dict(cycle=n+1,mean_C=yy.mean(),half_range_C=np.ptp(yy)/2))
with (DATA/'positive_only_cycles.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=cycles[0]);writer.writeheader();writer.writerows(cycles)
# Preserve the full six-channel history and visibly identify the fit interval.
fig,ax=plt.subplots(2,1,figsize=(10,7),sharex=True)
for k in ['TEC_C','T1_C','T2_C','T3_C','T4_C','T5_C']:
    ax[0].plot([float(r['time_ms'])/1000-origin for r in rows],[float(r[k]) for r in rows],label=k)
ax[0].axvspan(lo-origin,hi-origin,color='gray',alpha=.2,label='Selected TEC comparison interval')
ax[0].set(ylabel='Raw temperature (°C)',title='Positive-only PWM: ua=30, ub=10, period=100 s');ax[0].legend(ncol=3,fontsize=8)
ax[1].plot([float(r['time_ms'])/1000-origin for r in rows],[float(r['signed_pwm']) for r in rows],color='black');ax[1].set(xlabel='Time from sine phase origin (s)',ylabel='Applied PWM')
for a in ax:a.grid(alpha=.2)
fig.tight_layout();fig.savefig(FIG/'06_positive_only_history.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(3,2,figsize=(11,8),sharex='col')
for col,(tt,yy,uu,pp,label) in enumerate([(bt,by,bu,bpred,'Zero-centered: ua=0, ub=50'),(t,y,u,pred,'Positive-only: ua=30, ub=10')]):
    z=tt-tt[0];ax[0,col].plot(z,yy,label='Measured TEC');ax[0,col].plot(z,pp,'--',label='Sine + drift fit');ax[0,col].set_title(label);ax[0,col].legend(fontsize=8)
    ax[1,col].plot(z,uu,color='black');ax[2,col].plot(z,yy-pp);ax[2,col].axhline(0,color='gray',lw=.6)
    for j,ylabel in enumerate(['Temperature (°C)','Applied PWM','Residual (°C)']):ax[j,col].set_ylabel(ylabel);ax[j,col].grid(alpha=.2)
    ax[2,col].set_xlabel('Time in selected interval (s)')
fig.tight_layout();fig.savefig(FIG/'07_zero_vs_positive_settled.png',dpi=160);plt.close(fig)
provenance=dict(source=str(RAW.relative_to(ROOT)),snapshot=str(snap.relative_to(ROOT)),raw_sha256=hashlib.sha256(blob).hexdigest(),analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),window_start_s=lo,window_end_s=hi,selection='Last two complete 100 s cycles; descriptive TEC repeatability, not all-sensor stationarity')
(DATA/'positive_only_settled_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
report=['# S18.4: Positive-only PWM comparison','',f'Settings: **ua=30 PWM, ub=10 PWM, period=100 s**. Applied PWM remains positive at 20–40, without clipping; safety is OK throughout the selected interval. Raw recording: [{RAW.name}](../../../'+str(RAW.relative_to(ROOT))+').','',f'Use Arduino time **{lo:.3f}–{hi:.3f} s**, the last two complete cycles in the saved snapshot. Their TEC means are {cycles[-2]["mean_C"]:.3f} and {cycles[-1]["mean_C"]:.3f} °C; half-ranges are {cycles[-2]["half_range_C"]:.3f} and {cycles[-1]["half_range_C"]:.3f} °C. This supports approximate TEC periodic repeatability. It does not establish that every downstream rod sensor is settled.','', '![Complete history](../figures/06_positive_only_history.png)','', '![Comparison and residuals](../figures/07_zero_vs_positive_settled.png)','', '| Quantity | Zero-centered | Positive-only |','|---|---:|---:|']
for key,label in [('mean_C','Mean TEC (°C)'),('amplitude_C','Fundamental amplitude (°C)'),('lag_rad','Phase lag relative to applied PWM (rad)'),('rms_C','RMS sine + drift residual (°C)'),('drift_C_per_min','Fitted drift (°C/min)'),('amplitude_per_PWM','Amplitude / ub (°C/PWM)'),('relative_rms','RMS / fundamental amplitude')]:
    report.append(f'| {label} | {metrics[0][key]:.4f} | {metrics[1][key]:.4f} |')
report += ['', 'Both fits use temperature = constant + linear drift + sine + cosine at the recorded 100 s period; the reported mean is at the interval midpoint. Phase is measured relative to the fitted applied PWM, not the unused temperature setpoint. Residuals therefore describe deviations after removing linear drift.', '', 'Prediction: staying on the heating branch removes heating/cooling gain switching, so an ideal constant-susceptibility one-lump response is sinusoidal. The operating mean is approximately Troom + χh ua. Actual response can still contain thermal lag and temperature-dependent effects.', '', 'The positive-only run uses ub=10 instead of the baseline ub=50 after the earlier ua=100/ub=50 pilot reached the stop threshold. The amplitude reduction is permitted for safety and is retained explicitly here. Absolute residuals alone cannot establish improvement: compare RMS/amplitude as well. Different mean temperatures and PWM amplitudes prevent attribution to polarity reversal alone.', '', f'The normalized RMS changes from {metrics[0]["relative_rms"]:.3f} to {metrics[1]["relative_rms"]:.3f}. '+('The positive-only trace is more nearly sinusoidal by this descriptive measure.' if metrics[1]['relative_rms']<metrics[0]['relative_rms'] else 'This measure does not show improved sinusoidal quality in the positive-only trace.'), '', 'The GUI ambient field was 22 °C; it is preserved as recorded, not presented as a verified air-temperature measurement. The earlier interrupted pilot and its shutdown evidence remain in [the pilot record](cutoff_pilot.md).', '', 'T3 contains abrupt drops during the selected interval, inconsistent with the other thermal traces. These raw values are retained visibly; T3 is not used in the TEC fit and this run does not validate settled rod-wide behavior. Check the T3 connection before later rod measurements.', '', 'Saved: exact input snapshot and event log, cycle table, comparison metrics, provenance, full six-temperature/PWM history, and both fitted TEC traces with residuals. No raw columns or acquisition files were changed.', '']
p=OUT/'positive_only/README.md'
old=p.read_text()
if not (p.parent/'cutoff_pilot.md').exists():(p.parent/'cutoff_pilot.md').write_text(old)
p.write_text('\n'.join(report))
main=OUT/'README.md';s=main.read_text();s+='\n## Reduced-amplitude S18.4 comparison\n\nThe [positive-only comparison](positive_only/README.md) uses ua=30, ub=10 PWM at 100 s, with the final two complete approximately repeatable TEC cycles. The earlier cutoff pilot is preserved separately.\n' if '## Reduced-amplitude S18.4 comparison' not in s else '';main.write_text(s)
print(json.dumps(dict(window=[lo,hi],metrics=metrics,cycles=cycles[-2:]),indent=2))
