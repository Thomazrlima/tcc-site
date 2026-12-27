# Supplemental stable-club probes for 2020 and 2026; source coverage, not ingestion.
from pathlib import Path
import json,runpy,concurrent.futures as cf
# Load function definitions only, because the first audit script starts its own run.
src=Path(__file__).with_name('audit-espn-core.py').read_text().split("out=Path('docs/espn-core-audit.json')")[0]
ns={'__file__':str(Path(__file__).with_name('audit-espn-core.py'))};exec(src,ns);sample=ns['sample']
teams=[('uru.1','2683','Peñarol'),('bol.1','2681','Bolívar'),('ecu.1','2686','Barcelona SC'),('per.1','2680','Alianza Lima'),('par.1','2675','Olimpia'),('ven.1','4811','Caracas'),('arg.1','16','River Plate'),('col.1','5264','Atlético Nacional'),('mex.2','10129','Leones Negros'),('arg.2','6','Chacarita')]
p=Path('docs/espn-extra-audit.json');rows=[]
with cf.ThreadPoolExecutor(max_workers=5) as e:
 futures=[e.submit(sample,*t,y) for t in teams for y in [2020,2026]]
 for f in cf.as_completed(futures):
  r=f.result();rows.append(r);p.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');print(r['league'],r['name'],r['requested'],r.get('athletes'),r.get('rosterCoverage',{}).get('goalAssists'),r.get('coreSample',{}).get('minutes'),flush=True)
