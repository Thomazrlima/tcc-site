from pathlib import Path
import json
P=Path(__file__).parent;H=P.parent;V=H/'ht168identity/new';W=H/'ht168identity/wire-src'
rows=json.load(open(P/'birth-records.json'))
code="""import {shortClub as originalShort} from './club-display.mjs';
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
"""
for d in [V,W]:
 (d/'display-identity-v168.mjs').write_text(code)
 (d/'display-identity-v168-data.mjs').write_text('export const births168='+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+';\n')
for d,stem in [(V,'app'),(W,'return-engine'),(V,'engine-fallback-src')]:
 s=(d/f'{stem}-v166.mjs').read_text()
 s=s.replace("import {shortClub} from './club-display.mjs';","import {shortClub168 as shortClub,canonicalClubName168,registerDisplayClubs168,profileBirth168} from './display-identity-v168.mjs';")
 s=s.replace("title=\"'+esc(name||'')+'\">'+esc(shortClub(name,ids))", "title=\"'+esc(canonicalClubName168(name))+'\">'+esc(shortClub(name,ids))")
 k="if(historicalIndex?.rosters)Object.assign(historicalIndex.rosters,currentClubCatalog.rosters);"
 assert k in s;s=s.replace(k,k+"\nregisterDisplayClubs168(archive.clubs);")
 s=s.replace("function crestSrc(id){return currentClubCatalog", "function crestSrc(id){if(String(id)==='16439')return './assets/verified/c16439-v168.webp';return currentClubCatalog")
 s=s.replace("const meta=[['Nascimento',fmtDate(b.dateOfBirth)]","const officialBirthFallback168=profileBirth168(p.id,h,currentPlayers,b.dateOfBirth);if(officialBirthFallback168)b.dateOfBirth=officialBirthFallback168.dob;const meta=[['Nascimento',fmtDate(b.dateOfBirth)]")
 k="a==='Nascimento'&&h.season===2026&&identityCaseFor(p.id)?.cbfDob!==identityCaseFor(p.id)?.dob?"
 s=s.replace(k,"a==='Nascimento'&&officialBirthFallback168?uiHelp('Fonte do nascimento','<p>Cadastro oficial CBF da temporada, pelo identificador do atleta. <a href=\"'+esc(officialBirthFallback168.source)+'\" target=\"_blank\" rel=\"noopener\">Fonte CBF ↗</a>.</p>'): "+k)
 assert 'registerDisplayClubs168(archive.clubs)' in s and 'officialBirthFallback168' in s and "c16439-v168.webp" in s
 (d/f'{stem}-v168.mjs').write_text(s)
for f in ['index.html','build.html']:
 p=V/f;p.write_text(p.read_text().replace('v166.mjs','v168.mjs'))
(V/'assets/verified/c16439-v168.webp').write_bytes((P/'saobernardo-espn.webp').read_bytes())
