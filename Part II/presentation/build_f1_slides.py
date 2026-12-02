"""Rebuild the F1 PDF, browser slideshow and rehearsal notes from saved evidence."""
from pathlib import Path
import csv, json, textwrap, subprocess, re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle, FancyArrowPatch
R=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent
A=O/'assets'; A.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':['Arial','DejaVu Sans'],'font.size':14,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#18354a','text.color':'#18354a','xtick.color':'#18354a','ytick.color':'#18354a','axes.edgecolor':'#a4b5bd','pdf.fonttype':42})
navy='#18354a'; teal='#008d94'; orange='#d66a2e'; muted='#526774'; red='#ad3942'
sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
def rows(p):return list(csv.DictReader((R/p).open()))
props=rows('Part II/results/physical_properties.csv')
sp=rows('docs/stage_6/spatial_fits/sensor_spatial_residuals.csv')
slides=[]; notes=[]
def base(title,sub='',source='',cue='',seconds=60,backup=False):
 f=plt.figure(figsize=(16,9),facecolor='#fbfcfc');f.text(.045,.91,title,size=28,weight='bold');
 if sub:f.text(.046,.86,sub,size=15,color=muted)
 f.text(.045,.035,source,size=8.5,color=muted)
 f.text(.95,.035,str(len(slides)+1),size=10,ha='right',color=muted)
 slides.append(f);notes.append({'title':title,'seconds':seconds,'backup':backup,'cue':cue,'source':source});return f
def txt(f,x,y,s,size=20,color=navy):f.text(x,y,s,size=size,color=color,va='top',linespacing=1.55)
def ax(f,rect):return f.add_axes(rect)
def table(f,rect,headers,data,widths=None,size=16):
 a=ax(f,rect);a.axis('off');t=a.table(cellText=data,colLabels=headers,cellLoc='center',loc='center',colWidths=widths);t.auto_set_font_size(False);t.set_fontsize(size);t.scale(1,2.0)
 for (i,j),c in t.get_celld().items():
  c.set_height(c.get_height()*(1.9 if i==0 else 1.35));c.set_edgecolor('#dce5e8');c.set_facecolor(navy if i==0 else ('#eaf4f4' if i%2 else '#ffffff'));c.set_text_props(color='white' if i==0 else navy,weight='bold' if i==0 else 'normal')
 return t
# Plain academic cover suits the scientific defense.
f=base('Thermal transport in an aluminum rod',source='F1 team presentation | December 2, 2026',seconds=25,cue='Benjamin opens: We measured how a periodic thermal disturbance becomes smaller and later along a rod, then used both effects to separate diffusion from side heat loss.')
txt(f,.05,.74,'The Angstrom method',30,teal);txt(f,.05,.58,'Benjamin Nakash-Kadener\nKian Wijnaendts',23);txt(f,.05,.34,'Diffusivity is more consistent across periods\nthan the inferred side heat loss',25)
txt(f,.05,.15,'Source revision: '+sha,10,muted);txt(f,.05,.11,'Draft slides: cite the same final frozen checkpoint as the write-up',12,red)
# apparatus
f=base('Six synchronized sensors define the experiment','TEC feedback drives the actuator, while T1 measures the rod boundary',source='Source: final thermal-transport analysis, apparatus section; docs/sensor_map',seconds=65,cue='Benjamin: Explain thermistor voltage dividers, Arduino averaging and serial records. Python computes PI from A0, signs select H-bridge direction and PWM magnitude controls duty. T1 measures the actual rod input after contact lag. Raw records preserve transitions. Mention zero-output stop, interlocks and hardware cutoff without claiming unarchived safety tests.')
a=ax(f,[.05,.39,.9,.35]);a.set_xlim(-.045,.22);a.set_ylim(-.04,.05);a.axis('off');a.add_patch(Rectangle((0,-.008),.205,.016,color='#c4d3db'));a.add_patch(Rectangle((-.018,-.023),.012,.046,color=orange));a.text(-.012,.033,'TEC / A0',ha='center',size=14)
xs=[0,.0275,.05,.08,.1075]
for i,x in enumerate(xs):a.plot(x,0,'o',color=teal,ms=9);a.text(x,.021,'T'+str(i+1),ha='center',size=15);a.text(x,-.027,f'{x*1000:g}',ha='center',size=12)
a.text(.205,.018,'Tip',ha='center',size=14);a.text(.14,-.027,'Position (mm)',size=12)
txt(f,.06,.32,'Arduino: average sensors → serial records\nPython: record data + calculate PI\nH-bridge: signed PWM → TEC heating/cooling',18);txt(f,.59,.32,'A0: feedback and safety\nT1 at x = 0: model boundary\nd = 12.7 mm, L = 205 mm',18)
# control
f=base('PI corrected mean and amplitude tracking','Common 100 s drive: 40 ± 14 °C, reduced from ±16 °C after safety-limited trials',source='Source: docs/stage_3/comparison_tb14/tracking_comparison.csv; A5 Question 1',seconds=70,cue='Benjamin: Static feedforward predicts steady equilibrium but misses dynamics. P reacts immediately to error. Integral action supplies the continuing command and reduces mean error. Compare the same drive settings. PI did not improve the 100 s phase lag relative to P. Cooling multiplier r=2.49016 applies before saturation, with anti-windup in PI. No saturation in these selected intervals. Initial and failed trials remain in the repository.')
table(f,[.045,.36,.91,.40],['Method','Mean error\n(°C)','Amplitude\nratio','Phase lag\n(°)','RMS error\n(°C)'],[['Feedforward','−1.435','0.249','75.19','9.681'],['P: 20, 0','−1.674','0.865','18.13','3.617'],['PI: 20, 0.5','−0.032','0.993','19.35','3.314']],size=17)
txt(f,.06,.28,'PI gains: Kp = 20 PWM/°C, Ki = 0.5 PWM/(°C s)',19);txt(f,.06,.20,'Same gains at 200 and 300 s reduced lag to 9.68° and 6.43°',19);txt(f,.06,.12,'Retrospective limits: 1 °C mean error, 10% amplitude error, 20° lag',14,muted)
# derivation: conservation on one segment
f=base('Derivation 1: balance energy on a short rod segment','Stored energy = axial heat in − axial heat out − side heat loss',source='Source: final thermal-transport analysis, governing model',seconds=55)
a=ax(f,[.08,.58,.83,.18]);a.set_xlim(0,1);a.set_ylim(0,1);a.axis('off');a.add_patch(Rectangle((.28,.24),.40,.55,facecolor='#c4d3db'))
for start,end in [((.04,.52),(.27,.52)),((.69,.52),(.94,.52)),((.48,.22),(.48,-.03))]:a.add_patch(FancyArrowPatch(start,end,arrowstyle='->',mutation_scale=20,color=teal,lw=2))
a.text(.03,.84,r'$Q(x)$',size=19);a.text(.73,.84,r'$Q(x+dx)$',size=19);a.text(.41,.47,r'$A\,dx$',size=20);a.text(.54,.05,r'$hP\,dx\,(T-T_\infty)$',size=17)
txt(f,.065,.49,r'$\rho cA\,dx\,\frac{\partial T}{\partial t}=Q(x)-Q(x+dx)-hP\,dx\,(T-T_\infty)$',25)
txt(f,.065,.34,r'$Q(x+dx)\simeq Q(x)+\frac{\partial Q}{\partial x}\,dx$',25)
txt(f,.065,.19,r'$\rho cA\,\frac{\partial T}{\partial t}=-\frac{\partial Q}{\partial x}-hP(T-T_\infty)$',27,teal)
# derivation: Fourier law and definitions
f=base('Derivation 2: Fourier’s law gives the rod equation','Constant k and cross-sectional area A',source='Source: final thermal-transport analysis, governing model and boundary conditions',seconds=55)
txt(f,.065,.77,r'$Q=-kA\frac{\partial T}{\partial x}\quad\Longrightarrow\quad-\frac{\partial Q}{\partial x}=kA\frac{\partial^2T}{\partial x^2}$',27)
txt(f,.065,.61,r'$\rho cA\frac{\partial T}{\partial t}=kA\frac{\partial^2T}{\partial x^2}-hP(T-T_\infty)$',28)
txt(f,.065,.46,r'$\theta=T-T_\infty,\quad\kappa=\frac{k}{\rho c},\quad\nu=\frac{hP}{\rho cA}$',26)
txt(f,.065,.31,r'$\frac{\partial\theta}{\partial t}=\kappa\frac{\partial^2\theta}{\partial x^2}-\nu\theta$',32,teal)
txt(f,.065,.15,'κ: m²/s; ν: s⁻¹. Each term has units K/s.\nBoundary: measured T1(t) at x = 0; insulated tip: ∂T/∂x at L = 0.',17)
# fit
f=base('Amplitude decay and phase delay give two slopes','200 s record, T1-T4 spatial regression, T5 kept as a diagnostic',source='Source: docs/stage_6/spatial_fits/sensor_spatial_residuals.csv, 1918.035-2918.035 s',seconds=70,cue='Kian: First fit every temperature with a mean plus sine and cosine at the known frequency. Use the cosine convention and unwrap phases. Then regress log amplitude and phase against measured position. A wrapped 2pi jump would create a false slope. Both slopes are needed because side loss changes attenuation as well as phase.')
r=[z for z in sp if float(z['period_s'])==200][:4];x=np.array([float(z['x_m']) for z in r]);b=np.array([float(z['amplitude_C']) for z in r]);ph=np.array([float(z['phase_rad']) for z in r]);
for rect,y,label in [([.07,.35,.38,.39],np.log(b),'ln amplitude (°C)'),([.56,.35,.38,.39],ph,'Unwrapped phase (rad)')]:
 a=ax(f,rect);a.plot(x*1000,y,'o',color=teal,ms=8);coef=np.polyfit(x,y,1);a.plot(x*1000,np.polyval(coef,x),color=navy);a.set_xlabel('Position (mm)');a.set_ylabel(label);a.grid(alpha=.15)
txt(f,.07,.22,r'$\ln B=\ln B_0-qx$'+'       '+r'$\phi=\phi_0-q^\prime x$',23);txt(f,.07,.12,'200 s: q = 13.651 m⁻¹, q′ = 13.271 m⁻¹',19)
# concise oscillatory solution and inferred parameters
f=base('The oscillatory solution connects the slopes to κ and ν','θ = T − T∞; the real part of the expression below is the oscillatory temperature',source='Source: final thermal-transport analysis, harmonic inference; 200 s representative record')
txt(f,.06,.77,r'$\widetilde\theta=B_0e^{-(q+iq^\prime)x}e^{i(\omega t+\phi_0)}$',28,teal)
txt(f,.06,.65,r'$i\omega=\kappa(q+iq^\prime)^2-\nu=\kappa(q^2-q^{\prime 2})-\nu+2i\kappa qq^\prime$',25)
txt(f,.06,.53,r'$\mathrm{Real:}\ 0=\kappa(q^2-q^{\prime 2})-\nu\qquad\mathrm{Imaginary:}\ \omega=2\kappa qq^\prime$',23)
txt(f,.06,.39,r'$\kappa=\frac{\omega}{2qq^\prime},\qquad\nu=\kappa(q^2-q^{\prime 2})$',29,teal)
txt(f,.06,.24,r'$[\kappa]=\frac{\mathrm{s}^{-1}}{\mathrm{m}^{-2}}=\mathrm{m}^2/\mathrm{s},\quad[\nu]=\frac{\mathrm{m}^2}{\mathrm{s}}\mathrm{m}^{-2}=\mathrm{s}^{-1}$',23)
txt(f,.06,.12,'200 s: κ = 8.671 × 10⁻⁵ m²/s; ν = 8.88 × 10⁻⁴ s⁻¹',17)
f=base('Convert κ and ν into k and h, with dimensional checks',source='Source: Part II/results/physical_properties.csv; material assumptions and joint Monte Carlo analysis')
txt(f,.06,.80,'ρ: density = 2700 kg/m³       c: specific heat = 896 J/(kg K)\nP: rod perimeter = πd (m)       d: diameter = 0.0127 m\nA: cross-sectional area = πd²/4 (m²); therefore A/P = d/4.',18)
txt(f,.06,.60,r'$k=\rho c\kappa,\qquad h=\frac{\nu\rho cA}{P}=\frac{\nu\rho cd}{4}$',28)
txt(f,.06,.45,r'$[k]=\frac{\mathrm{kg}}{\mathrm{m}^3}\frac{\mathrm{J}}{\mathrm{kg\ K}}\frac{\mathrm{m}^2}{\mathrm{s}}=\frac{\mathrm{W}}{\mathrm{m\ K}}$',24)
txt(f,.06,.32,r'$[h]=\frac{1}{\mathrm{s}}\frac{\mathrm{J}}{\mathrm{m}^3\mathrm{K}}\mathrm{m}=\frac{\mathrm{W}}{\mathrm{m}^2\mathrm{K}}$',24)
txt(f,.06,.20,'200 s: k = 210 ± 9 W/(m K)',23,teal);txt(f,.55,.20,'h = 6.82 ± 0.49 W/(m² K)',23,teal)
txt(f,.06,.11,'± = standard deviation of 4,000 Monte Carlo results: resampled cycles + position/material variations.',14)
txt(f,.06,.065,'Conditional uncertainties; remaining systematic errors are not fully included.',12,red)
# frequency chart
f=base('Heat-loss estimates disagree across frequency','100 s gives negative passive loss; 300-500 s selections remain provisional',source='Source: Part II/results/physical_properties.csv; conditional Monte Carlo SDs',seconds=65,cue='Kian: Show conductivity consistency is only relative. The 400 s side-loss rate has the largest standardized discrepancy from 200 s, about 8.33 combined conditional SD under the earlier calculation. Long records contain five cycles but do not prove five retained cycles after settling. Preserve negative 100 s loss rather than repair it. Do not pool h.')
for rect,key,err,yl in [([.08,.28,.37,.47],'k_W_mK','k_W_mK_conditional_sd','Conductivity k (W/(m K))'),([.58,.28,.36,.47],'h_W_m2K','h_W_m2K_conditional_sd','Effective h (W/(m² K))')]:
 a=ax(f,rect);ps=np.array([float(z['period_s']) for z in props]);ys=np.array([float(z[key]) for z in props]);es=np.array([float(z[err]) for z in props]);a.errorbar(ps,ys,yerr=es,fmt='o',color=teal,capsize=5,ms=8);a.set_xlabel('Period (s)');a.set_ylabel(yl);a.set_xticks(ps);a.grid(alpha=.15)
 if key.startswith('h'):a.axhline(0,color=red,lw=1)
 else:a.axhspan(155.3,167,color='#dce5e8',label='Nominal literature comparisons');a.legend(fontsize=10,loc='lower left')
txt(f,.07,.14,'Similar diffusivity scale does not establish one consistent loss coefficient',20)
# validity
f=base('Radial uniformity and finite length require separate checks',source='Source: Part II/results/final_validity_checks.csv, finite_tip_checks.csv; Stage 6 mean fits',seconds=65,cue='Kian: Bi compares internal transverse conduction to side heat transfer. Small Bi supports one temperature per cross-section. It says nothing about tip reflections. Finite correction depends on distance from the tip as well as qL. Mean and periodic loss ratios disagree at 200 s. Position, contact, room drift and nonstationarity remain systematics.')
txt(f,.06,.73,'Cross-section approximation',23,teal);txt(f,.06,.62,r'$Bi_\perp=\frac{hd}{4k}\approx 1.03\times10^{-4}$',25);txt(f,.06,.46,'200 s periodic estimate\nSmall compared with 0.1\nSupports transverse uniformity',20)
txt(f,.55,.73,'Finite-tip correction at T4',23,teal);table(f,[.55,.39,.39,.28],['Period (s)','Complex correction'],[['300','6.04%'],['400','7.75%'],['500','9.66%']],size=16)
txt(f,.55,.31,'All exceed the selected 5% tolerance',17,red);txt(f,.06,.16,'200 s: mean fit m² = 26.81 m⁻², periodic ν/κ = 10.24 m⁻²',19)
# conclusion
f=base('Diffusion is clearer than a single heat-loss coefficient',source='Source: final thermal-transport analysis, conclusions and systematic-error discussion',seconds=35,cue='Both: Benjamin summarizes boundary control and measurement. Kian gives the inference and limitation. End at ten minutes. The next most useful measurement is a repeated long-period run with independent ambient monitoring and verified post-settling cycles, before adding complexity to force agreement.')
txt(f,.065,.76,'What our results support',23,teal)
txt(f,.065,.67,'Oscillations shrink and arrive later along the rod.\nPI improves mean/amplitude tracking; κ stays near 8 × 10⁻⁵ m²/s.',21)
txt(f,.065,.49,'What limits our conclusion',23,red)
txt(f,.065,.40,'Heat loss varies with period; settling, finite-tip effects and ambient drift remain.',20)
txt(f,.065,.27,'What we would do next',23,teal)
txt(f,.065,.18,'Repeat a long-period run with independent room-temperature monitoring.\nVerify settling, then retain five complete cycles.\nRefit k and h to test whether the heat-loss disagreement persists.',19)
scripts=json.loads((O/'talk_script.json').read_text())
word_counts=[len(script.split()) for script in scripts]
# Allow 40 seconds across the talk for figure pointing and handovers.
raw_times=[600*w/sum(word_counts) for w in word_counts]
timings=[round(t) for t in raw_times]
timings[-1]+=600-sum(timings)
for n,seconds,script in zip(notes,timings,scripts): n['seconds']=seconds; n['cue']=script

with PdfPages(O/'F1_Kadener_Wijnaendts_slides.pdf') as pdf:
 for i,f in enumerate(slides):pdf.savefig(f);f.savefig(A/f'slide_{i+1:02}.png',dpi=90);plt.close(f)
for stale in A.glob('slide_*.png'):
 if int(stale.stem.split('_')[1]) > len(slides): stale.unlink()
# Browser presentation uses the same verified slide images and offers presenter notes.
html='''<!doctype html><html><head><meta charset="utf-8"><title>F1 thermal transport</title><style>body{margin:0;background:#101c25;color:white;font-family:Arial}section{display:none;height:100vh;align-items:center;justify-content:center}section.on{display:flex}img{max-width:100vw;max-height:100vh}aside{display:none;position:fixed;bottom:0;background:#102635ed;padding:20px;width:95%;font-size:20px}body.notes aside{display:block}nav{position:fixed;top:4px;right:12px;color:#527787;font-size:12px}@media print{section{display:block;page-break-after:always;height:auto}aside,nav{display:none}img{width:100%}@page{size:landscape;margin:0}}</style></head><body><nav>← → slides, N notes, F fullscreen</nav>'''
for i,n in enumerate(notes):
 import html as h
 html+=f'<section class="{"on" if i==0 else ""}"><img src="assets/slide_{i+1:02}.png"><aside>{h.escape(n["cue"])}</aside></section>'
html+='''<script>let i=0,s=[...document.querySelectorAll('section')];document.onkeydown=e=>{if(e.key==='ArrowRight'||e.key===' '){i=Math.min(i+1,s.length-1)}if(e.key==='ArrowLeft')i=Math.max(i-1,0);if(e.key.toLowerCase()==='n')document.body.classList.toggle('notes');if(e.key.toLowerCase()==='f')document.documentElement.requestFullscreen();s.forEach((v,j)=>v.classList.toggle('on',j===i))}</script></body></html>'''
(O/'F1_slideshow.html').write_text(html)
note='# F1 rehearsal notes\n\n11 slides, planned timing '+str(sum(n['seconds'] for n in notes))+' seconds. No backup slides. Suggested split: Benjamin slides 1-5, Kian slides 6-10, both slide 11. Rehearse once with a timer.\n\n**Checkpoint:** slides cite source HEAD '+sha+'. The write-up still says checkpoint pending. Freeze the final reviewed analysis and put the same final pushed hash in both documents before submission.\n\n'
note+='**How to rehearse:** The full script is about '+str(sum(len(x.split()) for x in scripts))+' words. Aim for about 145 words per minute while speaking, leaving brief pauses to point to figures. The per-slide budgets total ten minutes; test them aloud. Time a rehearsal; pacing determines the final length. Benjamin presents slides 1–5, Kian 6–10, and split slide 11.\n\n**Required story coverage:** (1) hardware/software/boundary: slides 2–3; (2) conservation and Fourier law: slides 4–5; (3) measured slopes: slide 6; (4) k and h with units and uncertainty: slides 7–8; (5) credibility, limitations and next measurement: slides 9–11.\n\n'
elapsed=0
for i,n in enumerate(notes):
 speaker='Benjamin' if i<5 else ('Kian' if i<10 else 'Both')
 end_time=elapsed+n['seconds']
 time_label=f"{elapsed//60}:{elapsed%60:02d}–{end_time//60}:{end_time%60:02d}"
 note+=f'## {i+1}. {n["title"]}'+(' (backup)' if n['backup'] else f' ({n["seconds"]} s)')+f'\n\n**Speaker: {speaker} · Talk clock: {time_label}**\n\n'+'\n\n'.join('- '+point for point in re.split(r'(?<=[.!?])\s+(?=[A-Z])',n['cue']))+'\n\n'+n['source']+'\n\n'
 elapsed=end_time
(O/'speaker_notes.md').write_text(note)
(O/'README.md').write_text('# F1 presentation\n\nOpen `F1_slideshow.html` in a browser, or present `F1_Kadener_Wijnaendts_slides.pdf` fullscreen. Arrow keys advance slides. N toggles notes in the browser. Eleven slides target ten minutes; there are no backup slides. Rehearsal cues and source references are in `speaker_notes.md`.\n\nRebuild with `python3 "Part II/presentation/build_f1_slides.py"` using NumPy and Matplotlib. Saved evidence supplies all numbers. No raw measurements change. Review the source checkpoint and update both write-up and slides to the same frozen pushed revision before submission. The title slide marks this review step.\n')
print('Created',len(slides),'slides; main timing',sum(n['seconds'] for n in notes))
