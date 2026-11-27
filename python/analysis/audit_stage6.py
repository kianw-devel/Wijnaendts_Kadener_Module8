"""Check saved Stage 6 artifacts, links, source hashes and parameter spread."""
from pathlib import Path
import csv,json,hashlib,re
ROOT=Path(__file__).resolve().parents[2];D=ROOT/'docs/stage_6'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
checks=[]
for folder in ['', 'spatial_fits','validity_checks','temperature_histories','integrated_comparison']:
 for p in (D/folder).glob('*.md'):
  for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
   if '://' not in target:checks.append(dict(check='relative_link',file=str(p.relative_to(ROOT)),target=target,passed=(p.parent/target.split('#')[0]).exists()))
for name in ['temperature_histories/provenance.json','integrated_comparison/integrated_provenance.json']:
 p=D/name;v=json.loads(p.read_text())
 items=[(v['source'],v['sha256'])] if 'source' in v else [(v['measurement_source'],v['measurement_sha256']),(v['simulation_source'],v['simulation_sha256'])]
 for src,h in items:checks.append(dict(check='source_hash',file=str(p.relative_to(ROOT)),target=src,passed=hashlib.sha256((ROOT/src).read_bytes()).hexdigest()==h))
r=read(D/'spatial_fits/transport_results.csv');ref=r[1];spread=[]
for v in r:
 for k in ['kappa_m2_s','nu_per_s']:
  diff=float(v[k])-float(ref[k]);den=(float(v[k+'_sd'])**2+float(ref[k+'_sd'])**2)**.5
  spread.append(dict(period_s=v['period_s'],quantity=k,value=v[k],conditional_sd=v[k+'_sd'],reference_period_s=200,difference_from_reference=diff,difference_over_combined_conditional_sd=diff/den if v is not ref else 0))
for name,rows in [('artifact_checks.csv',checks),('frequency_consistency.csv',spread)]:
 with (D/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('Artifact checks:',len(checks),'failed:',sum(not v['passed'] for v in checks))
for v in spread:
 if v['quantity']=='nu_per_s':print(v['period_s'],round(v['difference_over_combined_conditional_sd'],2))
assert all(v['passed'] for v in checks),'Inspect artifact_checks.csv'
