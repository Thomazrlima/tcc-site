// Display reference only: do not modify the original TCC model inputs or targets.
export function historicalValuation(row,year,history=[]){
 const prefix=String(year);
 const valid=p=>p&&Number.isFinite(p.value)&&p.value>0&&String(p.date||'').startsWith(prefix+'-')&&!p.conflict;
 const recorded={value:row?.value,date:row?.valuationDate,source:row?.valuationSource};
 if(valid(recorded))return recorded;
 const candidates=history.filter(valid).sort((a,b)=>b.date.localeCompare(a.date));
 // conflicting same-day observations never silently substitute an authoritative value
 if(candidates.length>1&&candidates[0].date===candidates[1].date&&candidates[0].value!==candidates[1].value)return null;
 return candidates[0]||null;
}
