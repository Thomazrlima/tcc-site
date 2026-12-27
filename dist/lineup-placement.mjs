/** Deterministic schematic slot assignment from observed role or macro-position.
 *  This module changes presentation only; it does not generate new role evidence.
 */
import {formations,macroOf} from './formations.mjs';
const roleCompat={
 'Left Winger':['Left Midfield'],'Right Winger':['Right Midfield'],
 'Left Midfield':['Left Winger','Left Wing-Back'],'Right Midfield':['Right Winger','Right Wing-Back'],
 'Left-Back':['Left Wing-Back'],'Right-Back':['Right Wing-Back'],
 'Left Wing-Back':['Left-Back','Left Midfield'],'Right Wing-Back':['Right-Back','Right Midfield'],
 'Central Midfield':['Defensive Midfield','Attacking Midfield'],
 'Defensive Midfield':['Central Midfield'],'Attacking Midfield':['Central Midfield','Second Striker'],
 'Centre-Forward':['Second Striker'],'Second Striker':['Centre-Forward','Attacking Midfield']
};
export const macroCode=role=>({'goleiro':'G','defensor':'D','meio-campista':'M','atacante':'F'})[macroOf(role)]||null;
export const recognizedFormation=raw=>{const m=String(raw||'').match(/^\d+(?:-\d+){2,3}/)?.[0];return formations[m]?m:null};
export function observedAssignmentMode(observed,formation,fine=false){return observed?.verifiedPositions?(recognizedFormation(observed.formation)===formation?'observed':'fine'):fine?'fine':'macro'}
export const macroName=m=>({G:'Goleiro',D:'Defesa',M:'Meio-campo',F:'Ataque'})[m]||'Posição não informada';
function macroPriority(slot,p){
 if(!p.positionMacro)return 0;
 const m=macroCode(slot.role);if(m===p.positionMacro)return 40;
 // A wide role can use an adjacent macro group in the schematic. No
 // claimed left/right position is generated from a provider's G/D/M/F.
 if(p.positionMacro==='M'&&['Left Winger','Right Winger','Left Wing-Back','Right Wing-Back'].includes(slot.role))return 20;
 if(p.positionMacro==='F'&&['Left Midfield','Right Midfield','Attacking Midfield'].includes(slot.role))return 20;
 if(p.positionMacro==='D'&&['Left Wing-Back','Right Wing-Back','Left Midfield','Right Midfield'].includes(slot.role))return 10;
 return 0;
}
function compatibility(slot,p,mode){
 if(mode==='observed'){if(p.observedSlot===slot.id)return 140;if(p.position===slot.role)return 90;if(roleCompat[slot.role]?.includes(p.position))return 65;return macroPriority(slot,p);}
 if(mode==='macro'||p.positionMacro&&!p.position)return macroPriority(slot,p);
 if(p.position===slot.role)return 90;
 if(p.position&&roleCompat[slot.role]?.includes(p.position))return 65;
 return 0;
}
export function placeObservedXI(players,formation,{mode='fine',reserved={}}={}){
 const slots=(formations[formation]||[]).filter(s=>!reserved[s.id]),used=new Set(Object.values(reserved).map(p=>String(p.id))),unique=new Set();
 const pool=players.filter(p=>p&&p.id!=null&&!used.has(String(p.id))&&!unique.has(String(p.id))&&unique.add(String(p.id))).slice(0,11);
 // Maximize number of compatible slots, then quality of matches. No positional
 // assignment is made when source has no specific role or macro-position.
 const memo=new Map(),walk=(i,mask)=>{
   if(i===slots.length)return {score:0,items:[]};
   const key=i+':'+mask;if(memo.has(key))return memo.get(key);
   const skip=walk(i+1,mask);let best={score:skip.score,items:skip.items};
   for(let j=0;j<pool.length;j++){
      if(mask&(1<<j))continue;const weight=compatibility(slots[i],pool[j],mode);if(!weight)continue;
      const rest=walk(i+1,mask|(1<<j)),score=1000+weight+rest.score;
      if(score>best.score)best={score,items:[[slots[i],pool[j],weight],...rest.items]};
   }
   memo.set(key,best);return best;
 };
 const result=walk(0,0).items,placed=new Set(result.map(([,p])=>String(p.id)));
 return {pairs:result.map(([slot,player,weight])=>({slot,player,quality:weight})),unplaced:pool.filter(p=>!placed.has(String(p.id)))};
}
export function placeRoster(players,formation,{reserved={}}={}){
 // Roster can contain dozens of players, unlike a match XI. Fill exact role
 // evidence first, then adjacent roles, then same-year macro evidence, all
 // ordered by minutes (not by a fabricated score or official starting claim).
 const slots=(formations[formation]||[]).filter(s=>!reserved[s.id]),used=new Set(Object.values(reserved).map(p=>String(p.id))),out=[];
 const add=rule=>{for(const slot of slots){if(out.some(p=>p.slot.id===slot.id))continue;const player=players.find(p=>!used.has(String(p.id))&&rule(slot,p));if(!player)continue;used.add(String(player.id));out.push({slot,player})}};
 add((s,p)=>p.position===s.role);
 add((s,p)=>p.position&&roleCompat[s.role]?.includes(p.position));
 add((s,p)=>!p.position&&macroPriority(s,p)===40);
 add((s,p)=>!p.position&&macroPriority(s,p)>0);
 return out;
}

export function chooseSchemeForObserved(observed,mode,current){
 const preferred=recognizedFormation(observed?.formation);if(preferred)return preferred;
 if(!observed?.formation)return current;
 const back=parseInt(observed.formation,10);
 const options=Object.keys(formations);
 return options.map(f=>({f,n:placeObservedXI(observed.players,f,{mode}).pairs.length,backMatch:parseInt(f,10)===back?1:0})).sort((a,b)=>b.n-a.n||b.backMatch-a.backMatch)[0]?.f||current;
}

/** Choose the best fully compatible scheme for roster simulation; never override
 * an explicitly selected formation or fabricate missing role evidence. */
export function chooseRosterFormation(players,current){
 const options=Object.keys(formations);
 return options.map(f=>{const pairs=placeRoster(players,f);return {f,n:pairs.length,exact:pairs.filter(x=>x.slot.role===x.player.position).length,minutes:pairs.reduce((a,x)=>a+(x.player.minutes||0),0),same:f===current?1:0}}).sort((a,b)=>b.n-a.n||b.exact-a.exact||b.minutes-a.minutes||b.same-a.same)[0]?.f||current;
}
