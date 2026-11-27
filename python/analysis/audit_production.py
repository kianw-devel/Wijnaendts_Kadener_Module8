"""Audit raw PI production candidates against the existing Stage 4 criteria."""
from pathlib import Path
import csv,json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_5';OUT.mkdir(exist_ok=True)
cycles=[];checks=[];runs=[]
for pattern in ['run_20261123_101037*.csv','run_20261123_104402*.csv','run_20261123_111746*.csv','run_20261123_121220*.csv']:
 p=next(p for p in (ROOT/'python/run_data').glob(pattern) if not p.stem.endswith('_commands'))
 raw=p.read_bytes();rows=list(csv.DictReader(raw.decode().splitlines()));r=[v for v in rows if v['run_state']=='RUNNING' and v['control_mode']=='PI'];step=r[-1]['step'];r=[v for v in r if v['step']==step];T=float(r[-1]['period_s']);events=[json.loads(l) for l in p.with_name(p.stem+'_events.jsonl').read_text().splitlines() if l.strip()];o=next(e['phase_origin_s'] for e in events if e.get('event')=='sine_phase_origin' and str(e.get('segment_id'))==step)
 t=np.array([float(v['time_ms'])/1000 for v in r]);n=int((t[-1]-o)/T);passby={};means={}
 for ch in ['T1_C','T2_C','T3_C','T4_C','T5_C']:
  y=np.array([float(v[ch]) for v in r]);prev=None;passby[ch]=[];means[ch]=[]
  for k in range(n):
   mask=(t>=o+k*T)&(t<o+(k+1)*T);z=2*np.pi*(t[mask]-o)/T;A=np.column_stack([np.ones(sum(mask)),np.sin(z),np.cos(z)]);b=np.linalg.lstsq(A,y[mask],rcond=None)[0];m=dict(mean_C=b[0],amplitude_C=np.hypot(*b[1:]),phase_rad=np.arctan2(b[2],b[1]),residual_rms_C=np.sqrt(np.mean((y[mask]-A@b)**2)));m['signal_ratio']=m['amplitude_C']/m['residual_rms_C'];cycles.append(dict(file=p.name,period_s=T,cycle=k+1,channel=ch,**m));means[ch].append(m['mean_C']);passed=False
   if prev:
    dm=abs(m['mean_C']-prev['mean_C']);da=abs(m['amplitude_C']-prev['amplitude_C'])/prev['amplitude_C'];dp=abs((m['phase_rad']-prev['phase_rad']+np.pi)%(2*np.pi)-np.pi);passed=dm<=.1 and da<=.05 and dp<=.05 and m['signal_ratio']>=5;checks.append(dict(file=p.name,period_s=T,cycle=k+1,channel=ch,mean_change_C=dm,relative_amplitude_change=da,phase_change_rad=dp,signal_ratio=m['signal_ratio'],passed=passed))
   passby[ch].append(passed);prev=m
 # At least T1 plus two fixed downstream sensors must pass together.
 from itertools import combinations
 candidates=[]
 for sensors in combinations(['T2_C','T3_C','T4_C','T5_C'],2):
  selected=('T1_C',)+sensors
  for k in range(2,n):
   if all(passby[ch][k] and passby[ch][k-1] for ch in selected):candidates.append((k+1,','.join(selected)));break
 earliest=min(candidates) if candidates else None
 count=max(0,n-earliest[0]) if earliest else 0
 runs.append(dict(file=p.name,period_s=T,origin_s=o,active_end_s=t[-1],complete_cycles=n,earliest_settling_confirmation_cycle=earliest[0] if earliest else '',candidate_sensors=earliest[1] if earliest else '',complete_cycles_after_confirmation=count,five_postsettling_cycles_available=count>=5,max_gap_s=max(np.diff(t)),safety_states=','.join(sorted(set(v['safety'] for v in r))),peak_TEC_C=max(float(v['TEC_C']) for v in r),peak_T1_C=max(float(v['T1_C']) for v in r),sha256=hashlib.sha256(raw).hexdigest()))
 print(p.name,'meansT1',np.round(means['T1_C'],3),'meansT5',np.round(means['T5_C'],3),'confirmation',earliest,'after',count)
for name,data in [('run_audit.csv',runs),('cycle_fits.csv',cycles),('settling_checks.csv',checks)]:
 with (OUT/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
lines=['# Stage 5: production-record audit','','Working Stage 4 criteria are unchanged: mean change ≤0.10 °C, amplitude change ≤5%, phase change ≤0.05 rad, signal amplitude/residual RMS ≥5. Require two consecutive passing comparisons, then five subsequent complete periods. Search checks T1 plus at least two fixed downstream sensors together; this is a minimum sensor-count screen, not final model-validity certification.','','| Period (s) | Raw file | Complete cycles | Earliest confirmation cycle | Full cycles afterward | Five available? |','|---|---|---:|---:|---:|---|']
for r in runs:lines.append(f'| {r["period_s"]:.0f} | {r["file"]} | {r["complete_cycles"]} | {r["earliest_settling_confirmation_cycle"] or "No pass"} | {r["complete_cycles_after_confirmation"]} | {r["five_postsettling_cycles_available"]} |')
lines+=['','The four files include restarts/stops and new phase origins. They cannot be silently concatenated as uninterrupted settled cycles. Exported/run-start metadata does not establish prior settling before each restart. Startup and all raw values remain unchanged. The first cycle is assessed, not relabeled settled simply to reach a count of five.','','The 100/200 s Stage 4 pilots remain reusable candidates under their documented sensor-map and ambient limitations. For the 300/400/500 s files above, insufficient qualifying retained cycles must be reported as a protocol shortfall unless additional raw evidence is located. Existing files remain useful provisional measurements; no missing data are generated.','','See [run audit](run_audit.csv), [per-cycle fits](cycle_fits.csv), and [individual settling checks](settling_checks.csv). SHA-256 hashes identify the audited raw inputs. Source files remain under `python/run_data/`. Sensor-map applicability, room-temperature drift and exact acquisition checkpoint still need confirmation before final production certification.','']
(OUT/'README.md').write_text('\n'.join(lines))
