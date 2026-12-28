from pathlib import Path
P=Path(__file__).resolve().parent.parent/'ht155history'
for root in [P/'new',P/'wire-src']:
 s=(root/'historical-source-preference-v119.mjs').read_text()
 s=s.replace("preferred=new Set(['COL1-2024','MEX1-2021','MEX1-2023'])","preferred=new Set(['COL1-2024','MEX1-2021','MEX1-2023'])")
 # Partial coverage is an explicit whole-club selection; no player record merge.
 start=" if(!isPreferredHistoricalSource(league,year))return loadOriginal();"
 assert start in s
 s=s.replace(start,""" if(sourceKey(league,year)==='COL1-2025'){
  const [espn,api]=await Promise.allSettled([loadPreferredHistoricalList(league,year,{allowAlternative:true}),loadOriginal()]);
  const uncovered=new Set(['Millonarios','Once Caldas']);
  if(espn.status==='rejected'){
   if(api.status==='rejected')throw espn.reason;
   return {...api.value,sourceFallback:true,players:api.value.players.map(r=>({...r,sourceFallback:true,scope:(r.scope||'API histórico')+'; fonte ESPN indisponível'}))};
  }
  const observed=espn.value;
  // These exact two API club labels are the only complementary scope. Never aggregate cross-source stats.
  const remaining=api.status==='fulfilled'?api.value.players.filter(r=>uncovered.has(r.club)).map(r=>({...r,scope:(r.scope||'API histórico')+'; clube não coberto pelo recorte ESPN',sourcePreference:'clubScopeFallback'})):[];
  return {...observed,sourceFallback:api.status==='rejected',decision:'wholeClubScopeESPN18API2',scope:observed.scope+'; Millonarios e Once Caldas: API histórico, recortes separados',players:[...observed.players,...remaining]};
 }
"""+start)
 # profile lists keep all existing exact validated references and distinguish original source alternative
 s=s.replace("isPreferredHistoricalSource(r.league,r.season)?{...r,scope:(r.scope||'API histórico')+'; fonte alternativa, não somar'}:r","(isPreferredHistoricalSource(r.league,r.season)||sourceKey(r.league,r.season)==='COL1-2025'&&!['Millonarios','Once Caldas'].includes(r.club))?{...r,scope:(r.scope||'API histórico')+'; fonte alternativa, não somar'}:r")
 (root/'historical-source-preference-v155.mjs').write_text(s)
 s=(root/'historical-overlays-v119.mjs').read_text().replace('historical-source-preference-v119.mjs','historical-source-preference-v155.mjs')
 (root/'historical-overlays-v155.mjs').write_text(s)
for src,dest in [(P/'new/app-v153.mjs',P/'new/app-v155.mjs'),(P/'new/return-engine.mjs',P/'engine-fallback-src.mjs'),(P/'wire-src/return-engine.mjs',P/'wire-src/return-engine-v155.mjs')]:
 s=src.read_text().replace('historical-overlays-v119.mjs','historical-overlays-v155.mjs')
 # keep the existing link to the explicitly identifiable ESPN alternative, but accurately describe scope
 s=s.replace('Consultar recorte ESPN complementar (18 clubes)','Recorte ESPN (18 clubes) · outros 2 na API histórica')
 # fallback source must have relative imports resolve from the same directory
 if dest.name=='engine-fallback-src.mjs':dest=P/'new/engine-fallback-src.mjs'
 dest.write_text(s)
