// The player identity is canonical across clubs and divisions in the selected season.
// Do not hide the athlete from the general player list or from an actual club roster.
export function clubMembership(rows) {
 const map=new Map();
 for(const row of rows||[]){
  if(row.id==null)continue;
  const k=String(row.id);
  if(!map.has(k))map.set(k,new Set());
  for(const club of row.clubIds||[])map.get(k).add(String(club));
 }
 return map;
}
export function eligibleForClub(row,club,membership){
 if(club==null||club==='')return true;
 const id=String(club);
 return !(row?.clubIds||[]).map(String).includes(id)&&!membership?.get(String(row?.id))?.has(id);
}
