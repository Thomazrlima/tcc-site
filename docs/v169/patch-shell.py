from pathlib import Path
P=Path(__file__).parent;H=P.parent;D=H/'ht169filter'
s=(H/'ht168identity/entry.js').read_text()
s=s.replace("import clean from 'dompurify';","import clean from 'dompurify';\nimport {parseBudget,formatBudget} from './new/budget-format.mjs';")
s=s.replace('v168-identity-','v169-filter-')
s=s.replace("let index,request;","let index,request,fastFilterMarkup=null;")
anchor="function status(text){el('uiFeedback').textContent=text}"
code="""
function filterCountFast(){const xs=[...el('leagueOptions').querySelectorAll('input:not(:disabled)')];el('leagueSelectedCount').textContent=xs.filter(x=>x.checked).length+' de '+xs.length+' selecionadas';}
function filterPresetsFast(){const n=parseBudget(el('budget').value);el('boardBudgetPresets').querySelectorAll('[data-budget]').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.budget)===n)));}
function weightFast(){const enabled=el('customWeights').checked;[55,35,10].forEach((v,i)=>{if(!enabled)el('w'+i).value=v;el('w'+i).disabled=!enabled;el('w'+i+'v').value=el('w'+i).value+'%';});}
function openFilterFast(){
 if(loading||!fastFilterMarkup||String(el('boardYear').value)!=='2026')return false;
 const d=el('filterDialog');d.innerHTML=fastFilterMarkup;el('budget').value=el('boardBudget').value;el('advancedFilters').open=false;el('filterError').textContent='';
 filterCountFast();filterPresetsFast();d.showModal();mark('filter:shell-open');return true;
}
function readFilterFast(){
 return {budget:el('budget').value,minutes:el('minutes').value,minAge:el('minAge').value,maxAge:el('maxAge').value,fresh:el('fresh').value,historical:el('historical').checked,excludeClub:el('excludeClub').checked,customWeights:el('customWeights').checked,weights:[0,1,2].map(i=>el('w'+i).value),leagues:[...el('leagueOptions').querySelectorAll('input:checked:not(:disabled)')].map(x=>x.value)};
}
function applyFastDraft(draft){
 const target=el(view==='players'?'marketFilter':'openFilter');if(!target)return false;target.click();
 const dialog=el('filterDialog');if(!dialog.open)return false;
 const valid=[...el('leagueOptions').querySelectorAll('input:not(:disabled)')];if(draft.leagues.some(id=>!valid.some(x=>x.value===id))){el('filterError').textContent='A disponibilidade de competições mudou. Confira os critérios.';return false;}
 for(const k of ['budget','minutes','minAge','maxAge','fresh'])el(k).value=draft[k];el('historical').checked=draft.historical;el('excludeClub').checked=draft.excludeClub;
 valid.forEach(x=>x.checked=draft.leagues.includes(x.value));
 el('customWeights').checked=draft.customWeights;el('customWeights').dispatchEvent(new Event('change',{bubbles:true}));
 if(draft.customWeights)draft.weights.forEach((v,i)=>{el('w'+i).value=v;el('w'+i).dispatchEvent(new Event('input',{bubbles:true}));});
 el('applyFilters').click();mark('filter:live-applied');return true;
}
function handleFastFilterClick(e,button){
 if(!el('filterDialog').open||!button.closest('#filterDialog'))return false;
 e.preventDefault();
 if(button.id==='closeFilter'){el('filterDialog').close();return true;}
 if(button.dataset.budget){el('budget').value=formatBudget(Number(button.dataset.budget));el('budget').removeAttribute('aria-invalid');filterPresetsFast();return true;}
 if(button.id==='leagueSelectAll'||button.id==='leagueClear'){el('leagueOptions').querySelectorAll('input:not(:disabled)').forEach(x=>x.checked=button.id==='leagueSelectAll');filterCountFast();return true;}
 if(button.id==='resetWeights'){el('customWeights').checked=false;weightFast();return true;}
 if(button.id==='applyFilters'){
  const f=readFilterFast();if(parseBudget(f.budget)===null){el('filterError').textContent='Informe um teto válido, por exemplo 300 mil ou 1 milhão.';return true;}
  if(+f.minAge>+f.maxAge){el('filterError').textContent='A idade mínima não pode superar a máxima.';return true;}
  if(!f.leagues.length){el('filterError').textContent='Selecione pelo menos uma competição.';return true;}
  action={view,filter:f};el('filterDialog').close();mark('filter:shell-apply');activate();return true;
 }
 return true;
}
"""
assert anchor in s;s=s.replace(anchor,anchor+code)
# Replay draft after real engine takes over, without a second shell click. Original engine is authority.
s=s.replace("if(action?.view===view&&action.button){","if(action?.view===view&&action.filter){applyFastDraft(action.filter);return;}\n  if(action?.view===view&&action.button){")
s=s.replace("for(const [k,html] of Object.entries(views))if(html!==null)el(k).innerHTML=html;","fastFilterMarkup=views.filterDialog||null;\n for(const [k,html] of Object.entries(views))if(html!==null)el(k).innerHTML=html;")
s=s.replace("if(button){e.preventDefault();action={...action,view,button};activate()}","if(button){if(handleFastFilterClick(e,button))return;if(['openFilter','marketFilter'].includes(button.id)&&openFilterFast()){e.preventDefault();return;}e.preventDefault();action={...action,view,button};activate()}")
s=s.replace("if(e.target.matches(\"input:not(#playerSearch)\"))activate()","if(e.target.matches(\"input:not(#playerSearch)\")&&!e.target.closest('#filterDialog'))activate()")
s=s.replace("document.addEventListener('input',e=>{if(e.target.id===\"playerSearch\"&&!loading)return search();action={view,edit:e.target.id};activate()},opts);","document.addEventListener('input',e=>{if(e.target.closest('#filterDialog')){if(e.target.id==='budget')filterPresetsFast();if(e.target.id==='customWeights')weightFast();if(e.target.closest('#leagueOptions'))filterCountFast();if(/^w[0-2]$/.test(e.target.id))el(e.target.id+'v').value=e.target.value+'%';return;}if(e.target.id===\"playerSearch\"&&!loading)return search();action={view,edit:e.target.id};activate()},opts);")
# On navigation to different views, no use of stale filter draft.
assert s.count("mark('filter:shell-open')")==1 and s.count("if(handleFastFilterClick(e,button))")==1 and 'view,filter:f' in s
s=s.replace('let index,request,fastFilterMarkup=null;','let index,request,fastFilterMarkup=null,pendingFilter=null;')
s=s.replace("action={view,filter:f};el('filterDialog').close();","pendingFilter=f;action=null;el('filterDialog').close();")
s=s.replace('if(action?.view===view&&action.filter){applyFastDraft(action.filter);return;}','if(pendingFilter){const draft=pendingFilter;pendingFilter=null;if(!applyFastDraft(draft))return;}')
s=s.replace("if(!Object.hasOwn(views,view))return activate();","fastFilterMarkup=views.filterDialog||null;delete views.filterDialog;\n if(!Object.hasOwn(views,view))return activate();")
s=s.replace("fastFilterMarkup=views.filterDialog||null;\n for(const [k,html]", "for(const [k,html]")
(D/'entry.js').write_text(s)
p=D/'new/index.html';p.write_text(p.read_text().replace('shell-v168.mjs','shell-v169.mjs'))
# Snapshot using the same V168 unbundled engine with real filter HTML.
t=(H/'ht168identity/snapshot.py').read_text()
t=t.replace("else c.setAttribute('value',val)","else {c.setAttribute('value',val);if(c.type==='checkbox'||c.type==='radio')c.toggleAttribute('checked',document.getElementById(c.id).checked);c.toggleAttribute('disabled',document.getElementById(c.id).disabled)}")
# snapshot helper above requires every input/select to have id; checkbox league input IDs may be missing. Use deterministic paired nodes.
t=t.replace("for(let c of copy.querySelectorAll('input,select')){const val=document.getElementById(c.id).value;","const live=node.querySelectorAll('input,select');for(let [i,c] of [...copy.querySelectorAll('input,select')].entries()){const src=live[i],val=src.value;").replace("document.getElementById(c.id).checked","src.checked").replace("document.getElementById(c.id).disabled","src.disabled")
t=t.replace("# Render search index", "p.click('[data-nav=board]');p.click('#openFilter');p.wait_for_selector('#filterDialog[open]');views['filterDialog']=snapshot('filterDialog');p.click('#closeFilter');assert not p.locator('#filterDialog').evaluate('d=>d.open')\n# Render search index")
# No engine version substitution: V168 engine is unchanged, shell already has V169 build key.
t=t.replace(".replace('v166-dm-','v168-identity-').replace('engine-v166.mjs','engine-v168.mjs').replace('engine-fallback-v166.mjs','engine-fallback-v168.mjs')","")
(D/'snapshot.py').write_text(t)
