import {records} from './espn-residual-v160-data.mjs';
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&JSON.stringify([...a].map(String).sort())===JSON.stringify([...b].map(String).sort());
const rowFor=r=>records[r?.league+'|'+r?.id];
const rosterIndex=new Map(Object.values(records).map(x=>[x.league+'|'+x.clubId+'|'+x.sourceIds[0],x]));
export function applyESPN160(r){
 const x=rowFor(r);
 if(!x||!r.current||r.season!==2026||r.name!==x.name||r.games!==x.siteGames||r.minutes!==x.siteMinutes||r.goals!==x.siteGoals||!same(r.clubIds,[x.clubId])||!same(r.sourceIds,x.sourceIds)||r.dateOfBirth&&r.dateOfBirth!==x.dob||r.espnAlternate||r.assists!=null)return r;
 const position=r.id==='cbf:353336'&&r.league==='BRA2'&&!r.role?{role:'Right-Back',macro:'defensor',roleEvidence:'registered',roleSource:'FotMob · cadastro; 14 de 30 aparições como LD (14 sem posição no registro)',roleReference:'https://www.fotmob.com/players/540105/'}:{};
 return {...r,...position,dateOfBirth:r.dateOfBirth??x.dob,espnAlternate:x.stats,espnResidual160:true,espnResidualProof:x.sha256};
}
export function displayESPN160(raw,shown){
 if(!raw.espnResidual160||shown.displayScope!=='ESPN · 2026'||raw.espnAlternate?.season!==2026)return shown;
 const x=raw.espnAlternate;
 if(shown.games!==x.games||shown.minutes!==x.minutes||shown.goals!==x.goals||shown.assists!==x.assists)return shown;
 return {...shown,yellows:x.yellows??null,reds:x.reds??null,cardSources:{yellows:'ESPN · 2026',reds:'ESPN · 2026'},scope:'ESPN · 2026 · estatísticas da liga; minutagem oficial CBF preservada no registro primário'};
}
export function repairESPNRoster160(p,r){
 const x=rosterIndex.get(r.league+'|'+String(r.clubId)+'|'+String(p.sourceId));
 if(!x||r.season!==2026||p.identityQuarantined||p.profileBirth&&p.profileBirth!==x.dob||p.games!==x.siteGames||p.minutes!==x.siteMinutes||p.goals!==x.siteGoals||x.differingExposure)return p;
 // Roster preserves the official recorte; never substitute ESPN minutes/goals.
 const s=x.stats,q={...p};for(const f of ['assists','shots','shotsOnTarget','yellows','reds'])if(q[f]==null&&Number.isFinite(s[f])&&s[f]>=0)q[f]=s[f];
 if(q.shots!=null&&q.shotsOnTarget!=null&&q.shotsOnTarget>q.shots){q.shots=p.shots;q.shotsOnTarget=p.shotsOnTarget;}
 if(q.assists!==p.assists||q.yellows!==p.yellows||q.reds!==p.reds||q.shots!==p.shots||q.shotsOnTarget!==p.shotsOnTarget){q.observedCountsSource=x.source;q.observedCountsProof=x.sha256;q.scope='CBF · registro oficial; contagens ESPN verificadas no mesmo recorte';q.cardSources={yellows:p.yellows!=null?p.cardSources?.yellows:'ESPN · 2026',reds:p.reds!=null?p.cardSources?.reds:'ESPN · 2026'};}
 return q;
}
