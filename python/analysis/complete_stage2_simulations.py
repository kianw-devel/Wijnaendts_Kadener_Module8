"""S18.3 six-case one-lump simulation and equal-branch 300 s verification.
Uses supplied teaching parameters, not the historical measured-parameter S18.4 model.
"""
from pathlib import Path
import csv,json,hashlib,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/module8-matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/stage_2/six_case_simulation';OUT.mkdir(exist_ok=True)
ROOM=22.;TAU=80.;HEAT=.46;UB=50.
def fit(t,y,u,period):
 z=2*np.pi*t/period;X=np.column_stack([np.ones(len(t)),np.sin(z),np.cos(z)]);b=np.linalg.lstsq(X,y,rcond=None)[0];bu=np.linalg.lstsq(X,u,rcond=None)[0];pred=X@b;res=y-pred;lag=(np.arctan2(bu[2],bu[1])-np.arctan2(b[2],b[1])+np.pi)%(2*np.pi)-np.pi
 return dict(mean_minus_room_C=b[0]-ROOM,fundamental_amplitude_C=np.hypot(b[1],b[2]),phase_lag_deg=np.degrees(lag),residual_amplitude_C=np.ptp(res)/2),pred,res
def simulate(period,cool,dt=.05):
 duration=max(3000.,10*period);steps=int(round(duration/dt));Y=ROOM;t=np.arange(steps+1)*dt;y=np.empty(steps+1);y[0]=Y
 def f(t,T):
  u=UB*np.sin(2*np.pi*t/period);return (ROOM+(HEAT if u>=0 else cool)*u-T)/TAU
 for i in range(steps):
  now=t[i];k1=f(now,Y);k2=f(now+dt/2,Y+dt*k1/2);k3=f(now+dt/2,Y+dt*k2/2);k4=f(now+dt,Y+dt*k3);Y+=dt*(k1+2*k2+2*k3+k4)/6;y[i+1]=Y
 return t,y
results=[];series={};checks=[]
for period in (100,200,300):
 for cool in (.23,.46):
  t,y=simulate(period,cool);mask=(t>=t[-1]-3*period)&(t<t[-1]);tt=t[mask];yy=y[mask];u=UB*np.sin(2*np.pi*tt/period);m,pred,res=fit(tt,yy,u,period)
  # Independent Fourier fundamental and mean predictions for sign-dependent gain.
  omega=2*np.pi/period;expected_mean=UB*(HEAT-cool)/np.pi;expected_amp=UB*(HEAT+cool)/2/np.sqrt(1+(omega*TAU)**2)
  assert abs(m['mean_minus_room_C']-expected_mean)<1e-6 and abs(m['fundamental_amplitude_C']-expected_amp)<1e-6
  assert abs(m['phase_lag_deg']-np.degrees(np.arctan(omega*TAU)))<1e-6
  if cool==HEAT:assert m['residual_amplitude_C']<1e-7
  row=dict(period_s=period,chi_c_C_per_pwm=cool,chi_h_C_per_pwm=HEAT,ua_pwm=0,ub_pwm=UB,room_C=ROOM,initial_C=ROOM,tau_s=TAU,**m);results.append(row)
  name=f'period_{period}_chi_c_{cool:g}'.replace('.','p')
  with (OUT/(name+'.csv')).open('w',newline='') as f:
   w=csv.writer(f);w.writerow(['time_in_settled_interval_s','TEC_C','signed_pwm','fitted_TEC_C','residual_C']);w.writerows(zip(tt-tt[0],yy,u,pred,res))
  series[(period,cool)]=(tt-tt[0],yy,u,pred,res)
  if period==300 and cool==HEAT:
   amp=HEAT*UB/np.sqrt(1+(omega*TAU)**2);delta=np.arctan(omega*TAU);C=HEAT*UB*omega*TAU/(1+(omega*TAU)**2)
   analytic=ROOM+amp*np.sin(omega*t-delta)+C*np.exp(-t/TAU)
   err=float(np.max(abs(y-analytic)));assert err<1e-7
   startup=(t<=600);settled=(t>=t[-1]-300)
   fig,ax=plt.subplots(2,1,figsize=(9,6))
   for a,sel,title in zip(ax,[startup,settled],['Startup: T(0)=22 °C','Final settled cycle from the same run']):
    a.plot(t[sel],y[sel],label='RK4 numerical');a.plot(t[sel],analytic[sel],'--',label='Analytical including transient');a.set(title=title,xlabel='Time (s)',ylabel='TEC temperature (°C)');a.grid(alpha=.2);a.legend(fontsize=8)
   fig.tight_layout();fig.savefig(OUT/'300s_equal_branch_verification.png',dpi=150);plt.close(fig)
   with (OUT/'300s_equal_branch_full_trace.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['time_s','numerical_TEC_C','analytical_TEC_C','difference_C']);w.writerows(zip(t,y,analytic,y-analytic))
   checks.append(dict(check='300 s equal-branch analytical versus RK4 maximum error (°C)',value=err))
# Step-size check for nonlinear, sign-switching 300 s case.
t1,y1=simulate(300,.23,.05);t2,y2=simulate(300,.23,.025);difference=float(np.max(abs(y1-y2[::2])));assert difference<1e-6
checks.append(dict(check='300 s unequal-branch step-halving maximum difference (°C)',value=difference))
for path,rows in [(OUT/'simulation_table.csv',results),(OUT/'verification_checks.csv',checks)]:
 with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
# Required aligned PWM, temperature and residual panels at one common period.
fig,ax=plt.subplots(3,2,figsize=(11,8),sharex='col')
for col,cool in enumerate((.23,.46)):
 tt,y,u,pred,res=series[(300,cool)];ax[0,col].plot(tt,y,label='Numerical temperature');ax[0,col].plot(tt,pred,'--',label='Mean + fundamental fit');ax[0,col].set(title=f'300 s; χh=0.46, χc={cool:g}',ylabel='TEC temperature (°C)');ax[0,col].legend(fontsize=8)
 ax[1,col].plot(tt,u,color='black');ax[1,col].set(ylabel='Signed PWM')
 ax[2,col].plot(tt,res);ax[2,col].set(xlabel='Time in settled interval (s)',ylabel='Residual (°C)')
 if cool==HEAT:ax[2,col].set_ylim(-.01,.01);ax[2,col].text(.5,.9,'Zero within numerical precision',transform=ax[2,col].transAxes,ha='center',fontsize=8)
 for a in ax[:,col]:a.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'300s_aligned_branch_comparison.png',dpi=150);plt.close(fig)
# Updated experimental table: do not substitute 500 s or a PI-controlled 300 s run.
old=list(csv.DictReader((ROOT/'docs/stage_2/analysis_output/tec_metrics.csv').open()));exp=[]
for period in (100,200,300):
 matches=[r for r in old if float(r['period_s'])==period]
 if matches:
  r=matches[0];exp.append(dict(period_s=period,mean_minus_room_C=float(r['mean_at_window_midpoint_C'])-23.52,amplitude_C=float(r['fundamental_amplitude_C']),phase_lag_deg=float(r['lag_rad'])*180/np.pi,status=r['status']))
 else:exp.append(dict(period_s=period,mean_minus_room_C='',amplitude_C='',phase_lag_deg='',status='Missing zero-centered raw-PWM measurement; PI run does not substitute'))
with (OUT/'experimental_table.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=exp[0]);w.writeheader();w.writerows(exp)
lines=['# S18.3: Required six-case one-lump simulation','', 'Numerical solution of τth dT/dt = Troom + χ(u)u − T, with u=50 sin(2πt/period). Supplied teaching parameters: Troom=Tinitial=22 °C, τth=80 s, χh=0.46 °C/PWM. These are separate from the measured-parameter simulations in S18.4. Integrate from startup for at least 3000 s; fit the final three cycles with a constant plus sine and cosine. Residual amplitude is half its peak-to-peak range.','', '| Period (s) | χc (°C/PWM) | Mean − room (°C) | Fundamental amplitude (°C) | Phase lag (°) | Residual amplitude (°C) |','|---|---:|---:|---:|---:|---:|']
for r in results:lines.append(f'| {r["period_s"]} | {r["chi_c_C_per_pwm"]:.2f} | {r["mean_minus_room_C"]:.4f} | {r["fundamental_amplitude_C"]:.4f} | {r["phase_lag_deg"]:.3f} | {r["residual_amplitude_C"]:.5f} |')
lines+=['', '![Aligned plots](300s_aligned_branch_comparison.png)','', 'At fixed period, increasing χc from 0.23 to 0.46 removes the positive mean shift and even-harmonic residual, increases fundamental amplitude, and leaves fundamental phase lag unchanged. At fixed χc, longer periods increase temperature amplitude and decrease phase lag in degrees. The ideal mean shift does not depend on period. The unequal-branch residual repeats twice per PWM cycle, while the equal-branch residual is zero within numerical precision.','', '```math',r'\chi(u)u=\frac{u_b}{2}(\chi_h+\chi_c)\sin\omega t+\frac{u_b}{2}(\chi_h-\chi_c)|\sin\omega t|,',r'\overline T-T_{\rm room}=\frac{u_b(\chi_h-\chi_c)}{\pi},\quad B_1=\frac{u_b(\chi_h+\chi_c)}{2\sqrt{1+(\omega\tau_{\rm th})^2}},\quad\delta=\tan^{-1}(\omega\tau_{\rm th}).','```','', '## Equal-branch 300 s check','', '![Startup and settled analytical overlay](300s_equal_branch_verification.png)','',f'Maximum numerical/analytical discrepancy: **{checks[0]["value"]:.3g} °C**. Halving the RK4 time step from 0.05 to 0.025 s in the unequal-branch 300 s case changes the trace by at most **{difference:.3g} °C**. Each six-case fundamental and mean was also checked against the Fourier predictions above.','', 'The analytical transient C exp(−t/τth) cancels the negative sinusoidal contribution at t=0, making T(0)=Troom. The transient decays, leaving the mean plus periodic response. Substitution and coefficient matching are derived in the [main Stage 2 note](../README.md).','', '## Experimental table','', 'Ambient reference is the earlier six-sensor estimate, 23.52 °C, not a new independent air reading. Existing values below use the previously documented sine-plus-linear-drift experimental fit; this differs from the no-drift fit used for the simulation readout. Settling limitations remain.','', '| Period (s) | Mean − room (°C) | Amplitude (°C) | Phase lag (°) | Evidence |','|---|---:|---:|---:|---|']
for r in exp:
 vals=[f'{r[k]:.3f}' if r[k]!='' else 'Not measured' for k in ['mean_minus_room_C','amplitude_C','phase_lag_deg']];lines.append(f'| {r["period_s"]} | '+ ' | '.join(vals)+f' | {r["status"]} |')
lines+=['', 'The earlier 500 s run remains valid historical evidence but cannot fill the new 300 s row. The previous 200 s raw-PWM record contains only two complete cycles and substantial drift. The 100 s raw-PWM record is approximately repeatable for TEC. A fresh 300 s zero-centered measurement remains necessary; stronger 200 s settling evidence is also needed to fulfill the stated settled-record protocol.','', 'These are offline numerical solutions of the supplied model, not exported course-GUI readouts. If the instructor requires that interface, verify its displayed values and save its aligned plots too. No physical acquisition or GUI operation is claimed here.','', 'Reproduce: `python3 python/analysis/complete_stage2_simulations.py`. The table, settled traces, full 300 s equal-branch trace and verification errors are saved beside this note.','']
(OUT/'README.md').write_text('\n'.join(lines))
(OUT/'provenance.json').write_text(json.dumps(dict(analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),parameters=dict(room_C=ROOM,initial_C=ROOM,tau_s=TAU,chi_h=HEAT,ub_pwm=UB),method='RK4 0.05 s, checked at 0.025 s; independent mean/fundamental/phase checks',experimental_reference_sha256=hashlib.sha256((ROOT/'docs/stage_2/analysis_output/tec_metrics.csv').read_bytes()).hexdigest()),indent=2)+'\n')
p=ROOT/'docs/stage_2/README.md';s=p.read_text();h='## Revised 100/200/300 s protocol';add='\n'+h+'\n\nThe [six-case simulation and revised experimental table](six_case_simulation/README.md) use the new supplied parameters and periods. Missing 300 s raw-PWM data and the earlier 200 s settling limitation are explicit; the 500 s run is not substituted.\n';p.write_text(s if h in s else s+add)
print(results);print(checks)
