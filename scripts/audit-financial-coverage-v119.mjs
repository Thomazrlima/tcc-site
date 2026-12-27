import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=path.resolve(process.argv[2]); const read=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8'));
const {marketRecord}=await import(pathToFileURL(path.join(root,'market-period.mjs')));
const {budgetReferenceEligible}=await import(pathToFileURL(path.join(root,'asof-market.mjs')));
const {projectionIndex,projectionFor}=await import(pathToFileURL(path.join(root,'research-projection-v98.mjs')));
const {coherentDisplayRecord}=await import(pathToFileURL(path.join(root,'current-observations.mjs')));
const currentMarket=read('current-market-index.json').players;
const h=read('market-asof-history.json'),s=read('market-asof-update-v99.json');
Object.assign(h.players,s.players||{}); h.aliases={...(h.aliases||{}),...(s.aliases||{})}; const hist={...h.players};
for(const [sourceId,tmId] of Object.entries(h.aliases||{}))if(hist[tmId]&&sourceId.includes(':')&&!hist[sourceId])hist[sourceId]=hist[tmId];
const lowerFiles=["lower-bra3-01-v110.json","lower-bra3-02-v110.json","lower-bra4-01-v110.json","lower-bra4-02-v110.json","lower-bra4-03-v110.json","lower-bra4-04-v110.json","lower-bra4-05-v110.json","lower-uru1-01-v110.json"];
const rows=['current-players-2026.json','current-latam-tactical-2026.json','fotmob-latam-candidates-v115.json',...lowerFiles].flatMap(f=>read(f).players||[]);
for(const r of rows)if(r.marketReference&&Number.isFinite(r.marketReference.value)){const m=currentMarket[r.id];if(!m||m.date<r.marketReference.date)currentMarket[r.id]=r.marketReference;}
const projection=projectionIndex(read('research-2027-h1-projections-v98.json'));
const groups=new Map();const failures={};const keys=new Set();const exactCurrent=[];
for(const raw of rows){const r=coherentDisplayRecord(raw);const k=r.league+'|'+r.id;keys.add(k);const a=groups.get(k)||{id:String(r.id),name:r.name,league:r.league,minutes:0,market:false,currentMarket:false,eligibleMarket:false,projection:false,storedProjection:false,identifiable:false,marketWithoutProjection:false,anchorMismatch:false,eligibleUnder300k:false,forecastUnder300k:false};
 a.minutes=Math.max(a.minutes,r.minutes||0);a.identifiable||=/^\d+$/.test(String(r.id));
 const v=marketRecord(r,2026,currentMarket,hist),p=projectionFor(projection,r,2026,v),idx=projection.get(String(r.id)+'|'+r.league);
 a.market||=!!v;a.currentMarket||=!!v&&!v.carriedForward;a.eligibleMarket||=budgetReferenceEligible(v,2026);a.projection||=!!p;a.storedProjection||=!!idx;a.anchorMismatch||=!!idx&&!!v&&!p;
 if (/^\d+$/.test(String(r.id)) && v && Number.isFinite(r.age)) exactCurrent.push({id:String(r.id),league:r.league,age:r.age,minutes:r.minutes,anchor:v.value,anchorDate:v.date,carriedForward:v.carriedForward,existingProjection:!!p,source:r.source,sourceIds:r.sourceIds||[],canonicalTmId:r.canonicalTmId??null,dateOfBirth:r.dateOfBirth??null,role:r.role??null});
 a.eligibleUnder300k||=budgetReferenceEligible(v,2026)&&v.value<=300000;a.forecastUnder300k||=!!p&&v.value<=300000;groups.set(k,a);
}
const metrics=['identifiable','market','currentMarket','eligibleMarket','projection','storedProjection','anchorMismatch','eligibleUnder300k','forecastUnder300k'];
const m={};for(const r of groups.values()){const a=m[r.league]||{total:0,minutes900:0,...Object.fromEntries(metrics.map(k=>[k,0])),market900:0,projection900:0,eligibleMarket900:0,noMarket900:0,marketNoProjection900:0};a.total++;a.minutes900+=Number(r.minutes>=900);for(const k of metrics)a[k]+=Number(r[k]);if(r.minutes>=900){a.market900+=Number(r.market);a.projection900+=Number(r.projection);a.eligibleMarket900+=Number(r.eligibleMarket);a.noMarket900+=Number(!r.market);a.marketNoProjection900+=Number(r.market&&!r.projection);}m[r.league]=a;}
const result={rows:rows.length,uniquePlayers:new Set([...groups.values()].map(r=>r.id)).size,playerLeague:groups.size,projectionKeys:projection.size,leagues:m};console.log(JSON.stringify(result,null,2));
const rootOut=process.argv[3];if(rootOut){fs.writeFileSync(path.join(rootOut,'coverage.json'),JSON.stringify(result,null,2));fs.writeFileSync(path.join(rootOut,'current-candidates.json'),JSON.stringify(exactCurrent));fs.writeFileSync(path.join(rootOut,'coverage.csv'),['league,'+Object.keys(Object.values(m)[0]).join(','),...Object.entries(m).map(([k,v])=>[k,...Object.values(v)].join(','))].join('\n')+'\n');}
