import json
from pathlib import Path
H=Path(__file__).parent.parent;P=H/'ht161partial';V=P/'new';W=P/'wire-src';data=json.load(open(H/'halftime-ledger-partial-v161/expanded.json'))['profiles']
code="""import {profiles} from './partial-census-v161-data.mjs';
export function mergePartial161(records,lg){
 if(!['BRA1','BRA2'].includes(lg))return;
 for(const [k,rows]of Object.entries(profiles)){
  if(!k.startsWith(lg+'|'))continue;const old=records[k]||[];
  for(const x of rows){
   if(x.phase!==lg||!x.exactExposure||x.games<=0||x.minutes<300)continue;
   const match=old.filter(q=>String(q.providerId)===String(x.providerId)&&String(q.clubId)===String(x.clubId)&&(q.phase||lg)===x.phase);
   if(match.length>1)continue;
   if(match.length===1){const q=match[0];if(q.minutes!==x.minutes||q.games!==x.games)continue;const extras=Object.fromEntries(Object.entries(x.metrics).filter(([k,v])=>q.metrics?.[k]==null&&Number.isFinite(v.v)&&v.v>=0));if(Object.keys(extras).length){const original=Object.keys(q.metrics||{}).length;q.metrics={...q.metrics,...extras};q.partialCensus161=true;q.originalMetricCount161=original;}continue;}
   // Refuse competing identities for the same club/phase.
   if(old.some(q=>String(q.clubId)===String(x.clubId)&&(q.phase||lg)===x.phase))continue;
   old.push({...x,partialCensus161:true,originalMetricCount161:0});
  }
  records[k]=old;
 }
}
"""
for d in [V,W]:
 (d/'partial-census-v161.mjs').write_text(code)
 (d/'partial-census-v161-data.mjs').write_text('export const profiles='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
 s=(d/'profile-technical-v144.mjs').read_text()
 s=s.replace("const names={","const names={big_chances_missed_p90:'Grandes chances perdidas /90',errors_lead_to_shot_p90:'Erros que geraram finalização /90',penalties_won_p90:'Pênaltis sofridos pela equipe após ação do atleta /90',penalties_conceded_p90:'Pênaltis cometidos /90',")
 # More natural, unambiguous football terminology.
 s=s.replace('Pênaltis sofridos pela equipe após ação do atleta /90','Pênaltis conquistados /90')
 s=s.replace("'xgot_p90','non_penalty_xg_p90','shots_p90'","'xgot_p90','non_penalty_xg_p90','big_chances_missed_p90','shots_p90'").replace("'big_chances_created_p90','line_breaking_passes_p90'","'big_chances_created_p90','penalties_won_p90','line_breaking_passes_p90'").replace("'defensive_actions_p90','dribbled_past_p90'","'defensive_actions_p90','errors_lead_to_shot_p90','penalties_conceded_p90','dribbled_past_p90'")
 old="Math.max(0,...sources.filter(x=>x.label==='FotMob').map(x=>Object.keys(x.metrics||{}).length)),advanced=richer?[summary]:sources.filter(x=>x.label==='FotMob');if(!advanced.length)advanced.push(summary);"
 new="Math.max(0,...sources.filter(x=>x.label==='FotMob').map(x=>x.partialCensus161?x.originalMetricCount161:Object.keys(x.metrics||{}).length)),advanced=richer?[summary]:sources.filter(x=>x.label==='FotMob');if(richer){for(const x of sources.filter(q=>q.label==='FotMob'&&q.partialCensus161)){const metrics=Object.fromEntries(Object.entries(x.metrics).filter(([k,m])=>summary.metrics?.[k]==null&&Number.isFinite(m?.v)));if(Object.keys(metrics).length)advanced.push({...x,metrics,supplemental161:true});}}if(!advanced.length)advanced.push(summary);"
 assert old in s;s=s.replace(old,new)
 # Show provider on supplemental separate block, even without opening the info tip.
 s=s.replace("+(x.name?' · '+esc(x.name):'')+'</div>'+renderRows", "+(x.name?' · '+esc(x.name):'')+(x.supplemental161?' · FotMob':'')+'</div>'+renderRows")
 (d/'profile-technical-v161.mjs').write_text(s)
for d,stem in [(V,'app'),(W,'return-engine'),(V,'engine-fallback-src')]:
 s=(d/f'{stem}-v160.mjs').read_text();s="import {mergePartial161} from './partial-census-v161.mjs';\n"+s
 s=s.replace("from './profile-technical-v144.mjs'","from './profile-technical-v161.mjs'")
 s=s.replace('mergeResidual159Profiles(fotmobProfiles,k);','mergeResidual159Profiles(fotmobProfiles,k);mergePartial161(fotmobProfiles,k);')
 assert s.count('mergePartial161(fotmobProfiles,k)')==2
 (d/f'{stem}-v161.mjs').write_text(s)
for f in ['index.html','build.html']:
 s=(V/f).read_text().replace('v160.mjs','v161.mjs');(V/f).unlink();(V/f).write_text(s)
