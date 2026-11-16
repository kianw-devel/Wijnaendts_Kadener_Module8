"""Assemble the matching 100 s comparison from preserved analysis snapshots."""
from pathlib import Path
import csv,json,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];BASE=ROOT/'docs/stage_3';OUT=BASE/'comparison_tb14';OUT.mkdir(exist_ok=True)
result=[];fig,ax=plt.subplots(3,2,figsize=(12,9),sharex='col')
for i,(folder,label) in enumerate([('feedforward_tb14','Feedforward'),('p_only_tb14','P-only, Kp=20'),('pi_tb14','PI, Kp=20, Ki=0.5')]):
 d=BASE/folder;m=next(csv.DictReader((d/'tracking_metrics.csv').open()));pr=json.loads((d/'provenance.json').read_text());rs=list(csv.DictReader((d/pr['snapshot']/'raw.csv').open()));lo,hi=float(m['window_start_s']),float(m['window_end_s']);rs=[r for r in rs if lo<=float(r['time_ms'])/1000<hi and r['run_state']=='RUNNING']
 t=np.array([float(r['time_ms'])/1000 for r in rs]);y=np.array([float(r['TEC_C']) for r in rs]);sp=np.array([float(r['setpoint_C']) for r in rs]);u=np.array([float(r['signed_pwm']) for r in rs])
 result.append(dict(method=label,Ta_C=40,Tb_C=14,period_s=100,kp='' if i==0 else 20,ki='' if i==0 else (0 if i==1 else .5),mean_TEC_C=float(m['mean_TEC_C']),mean_error_measured_minus_requested_C=float(m['mean_TEC_C'])-40,amplitude_C=float(m['amplitude_C']),amplitude_ratio=float(m['amplitude_C'])/14,phase_lag_deg=float(m['phase_lag_rad'])*180/np.pi,rms_tracking_error_C=float(m['rms_tracking_error_C']),saturation_fraction=float(m['saturated_fraction']),window_start_s=lo,window_end_s=hi,raw_source=pr['source']))
 ax[i,0].plot(t-lo,sp,'--',label='Requested');ax[i,0].plot(t-lo,y,label='Measured TEC');ax[i,0].set(title=label,ylabel='Temperature (°C)');ax[i,0].legend(fontsize=8)
 ax[i,1].plot(t-lo,u,color='black');ax[i,1].set(title=label,ylabel='Applied signed PWM')
 for a in ax[i]:a.grid(alpha=.2)
for a in ax[-1]:a.set_xlabel('Time in selected interval (s)')
fig.tight_layout();fig.savefig(OUT/'comparison.png',dpi=150);plt.close(fig)
with (OUT/'tracking_comparison.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=result[0]);w.writeheader();w.writerows(result)
lines=['# Matching 100 s comparison','', '**All methods: Ta=40 °C, Tb=14 °C, period=100 s.** P and PI use the same Kp=20 PWM/°C; PI adds Ki=0.5 PWM/(°C s). Cooling scaling and safety limits are unchanged.','', '| Method | Mean error (°C) | Fitted/requested amplitude | Phase lag (°) | RMS tracking error (°C) |','|---|---:|---:|---:|---:|']
for r in result:lines.append(f'| {r["method"]} | {r["mean_error_measured_minus_requested_C"]:+.3f} | {r["amplitude_ratio"]:.4f} | {r["phase_lag_deg"]:.2f} | {r["rms_tracking_error_C"]:.3f} |')
lines += ['', 'Mean error uses the fitted mean minus 40 °C. All fits use constant + sine + cosine at the recorded frequency without drift removal. RMS tracking error is calculated directly from measured TEC minus recorded requested setpoint. None of these selected intervals saturates.','', '![Matching comparison](comparison.png)','', 'Feedforward has substantial dynamic attenuation and phase lag. P-only improves amplitude and lag but retains mean droop. Adding integral action corrects most mean error and restores amplitude close to the target; in this dataset PI does not improve the approximately five-second lag compared with P-only.', '', 'Using the previously documented retrospective analysis tolerances—mean error ≤1 °C in magnitude, amplitude-ratio error ≤10%, phase lag ≤20°—PI meets all three; P-only misses mean and amplitude, and feedforward misses all three. These tolerances were not declared before acquisition, and do not replace safety or settling checks.','', 'Selected intervals: feedforward cycles 3–5 (small remaining downward mean drift); P-only cycles 1–3 (brief initial adjustment retained); PI cycles 2–4. They are approximate periodic comparison intervals, not a previously declared numerical settling pass. Full startup histories remain saved.','', '## Period comparison','', '| Period (s) | Requested amplitude (°C) | Mean TEC (°C) | Measured amplitude (°C) | Lag (°) |','|---|---:|---:|---:|---:|']
for per,folder in [(100,'pi_tb14'),(200,'period_200s/results'),(300,'period_300s/results')]:
 m=next(csv.DictReader((BASE/folder/'tracking_metrics.csv').open()));phase=float(m['phase_lag_deg']) if 'phase_lag_deg' in m else float(m['phase_lag_rad'])*180/np.pi
 lines.append(f'| {per} | 14 | {float(m["mean_TEC_C"]):.3f} | {float(m["amplitude_C"]):.3f} | {phase:.2f} |')
lines+=['', 'All three periods use Kp=20 and Ki=0.5. The 200 s and 300 s results retain the first three complete cycles at the user’s request, including startup and brief saturation in cycle 1. Their combined RMS/residual metrics therefore include startup; do not interpret them as a clean settled-only frequency comparison. No additional gain tuning was needed to obtain the recorded reduced-amplitude responses; repeatability and startup limitations remain explicit.','', 'The physical 100 s common-setting comparison is saved. The focused course-simulator P/PI comparison remains to be completed. Raw snapshots, per-run plots, metrics and earlier failed trials remain linked in the Stage 3 folders.','']
(OUT/'README.md').write_text('\n'.join(lines))
p=BASE/'README.md';s=p.read_text();marker='## Matching revised-amplitude comparison';add='\n'+marker+'\n\n[Feedforward/P/PI comparison at Tb=14 °C](comparison_tb14/README.md), with period comparison and documented startup/drift limitations.\n';p.write_text(s if marker in s else s+add)
print(result)
