import clean from 'dompurify';
const build='BUILD_HASH', manifest=PACK_HASHES;
const names=['scoutsul-v4-board','scoutsul-v9-settings'];
const prefs=()=>JSON.stringify(names.map(k=>localStorage.getItem(k)));
const hex=async bytes=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
const db=new Promise((resolve,reject)=>{
 const r=indexedDB.open('halftime:returns:'+location.pathname,1);
 r.onupgradeneeded=()=>r.result.createObjectStore('data');
 r.onsuccess=()=>{r.result.onversionchange=()=>r.result.close();resolve(r.result)};
 r.onerror=r.onblocked=reject
}).catch(()=>null);
async function access(k,data){
 try{
 const d=await db;
 if(!d)return;
 return await new Promise((ok,no)=>{
 const t=d.transaction('data',data?'readwrite':'readonly'),s=t.objectStore('data'),r=data?s.put(data,k):s.get(k);
 t.oncomplete=()=>ok(r.result);t.onerror=t.onabort=no;
 })
 }catch{}
}
const read=k=>Promise.race([access(k),new Promise(ok=>setTimeout(ok,120))]);
let warm,restored=false,valid=new Set();
function warmPacks(){
 if(warm)return;
 warm=new Map();
 for(const [file,hash] of Object.entries(manifest)){
 const p=(async()=>{
  const data=await read(file);
  if(data instanceof ArrayBuffer&&await hex(data)===hash){
   mark(file+':hit');valid.add(file);return new Response(data)
  }
  const response=await fetch('./'+file);
  if(response.ok&&globalThis.crypto?.subtle){
   const bytes=await response.arrayBuffer();
   if(await hex(bytes)!==hash)throw Error('Pacote divergente');
   valid.add(file);access(file,bytes);return new Response(bytes)
  }
  return response
 })();
 p.catch(()=>{});warm.set(file,p)
 }
}
window.returnPack=file=>warm.get(file);
window.rememberBoard=(ready)=>{
 try{
 if(!ready||valid.size!==3||el('boardOrder').value!=='clubfit'||!el('boardResults').querySelector('[data-profile]'))return;
 const key=prefs(),[b,f]=JSON.parse(key).map(JSON.parse);
 if(!b||!f||f.selected.length||b.club!==el('boardClub').value||String(b.year)!==el('boardYear').value||!['2025','2026'].includes(String(b.year))||/carregando|indisponível|não carregou/i.test(b.boardNote?.text||''))return;
 const node=el('board').cloneNode(true);
 for(const c of node.querySelectorAll('input,select')){
 const val=el(c.id).value;
 if(c.tagName==='SELECT')for(const o of c.options)o.toggleAttribute('selected',o.value===val);
 else c.setAttribute('value',val)
 }
 const html=node.innerHTML;
 access('board',{build,key,html}).then(()=>mark('return:saved'))
 }catch{}
};
async function resumeBoard(key){
 const rec=await read('board');
 if(!rec||rec.build!==build||rec.key!==key||key!==prefs())return false;
 const [b]=JSON.parse(key).map(JSON.parse);
 const body=clean.sanitize(rec.html,{RETURN_DOM_FRAGMENT:true,FORBID_TAGS:['style','form','iframe','object','embed','script','base','link','meta'],ADD_TAGS:['use']});
 if(body.querySelector('#boardClub')?.value!==b.club||body.querySelector('#boardYear')?.value!==String(b.year)||!body.querySelector('#boardResults [data-profile]'))return false;
 for(const n of body.querySelectorAll('[style]'))if(/url\s*\(|@import/i.test(n.getAttribute('style')))n.removeAttribute('style');
 el('board').replaceChildren(body);
 restored=true;mark('return:hit');return true
}
