import {shortClub as originalShort} from './club-display.mjs';
import {births168} from './display-identity-v168-data.mjs';
const verifiedClubs=new Map();
export function registerDisplayClubs168(archive){
 for(const [key,name] of Object.entries(archive||{}))if(typeof name==='string'&&name.trim()&&!/^\d+$/.test(name.trim()))verifiedClubs.set(String(key),name);
}
export function canonicalClubName168(name){
 return String(name||'').split(/;\s*/).map(v=>/^\d+$/.test(v)&&verifiedClubs.has(v)?verifiedClubs.get(v):v).join('; ');
}
export function shortClub168(name,ids=[]){return originalShort(canonicalClubName168(name),ids);}
const same=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&JSON.stringify([...a].map(String).sort())===JSON.stringify([...b].map(String).sort());
export function profileBirth168(id,h,rows,existing){
 if(existing||h?.season!==2026||!['BRA1','BRA2'].includes(h.league)||!Array.isArray(h.clubs)||!h.clubs.length)return null;
 const q=births168[h.league+'|'+String(id)];if(!q)return null;const [cbfId,dob,clubs]=q;
 const exact=rows.filter(r=>String(r.id)===String(id)&&r.league===h.league&&r.season===2026&&r.current);
 if(exact.length!==1)return null;const r=exact[0],src=[...new Set(r.sourceIds||[])];
 if(r.dateOfBirth&&r.dateOfBirth!==dob||!same(src,['cbf:'+cbfId])||!same(r.clubIds,clubs)||!h.clubs.every(x=>clubs.includes(String(x))))return null;
 return {dob,source:'https://www.cbf.com.br/futebol-brasileiro/atletas/campeonato-brasileiro/serie-'+(h.league==='BRA1'?'a':'b')+'/2026/'+cbfId};
}
