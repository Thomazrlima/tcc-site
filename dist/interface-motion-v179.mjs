// A presentation-only layer. No changes to calculations, data, routing, controls, or layout.
const root=document.documentElement, $=(s,p=document)=>p.querySelector(s);
const shell=$('#shell'), still=matchMedia('(prefers-reduced-motion:reduce)');
const intro=$('#ht-motion-intro'), introLogo=$('#ht-motion-logo'), introBg=$('#ht-motion-intro-bg'), logoFrames=$('#ht-motion-logo-elastic');
const bar=Object.assign(document.createElement('div'),{className:'ui-progress'});
bar.setAttribute('aria-hidden','true');document.body.append(bar);

const svgNS='http://www.w3.org/2000/svg';
const goalsMarkup='<path class="ht-ground" d="M4 34H196"/><g class="ht-net-left"><path class="ht-net" d="M23 10H10L4 34H23M8 18H23M6 26H23M15 10L12 34M19 10L18 34"/><path class="ht-post" d="M23 34V10H10"/></g><g class="ht-net-right"><path class="ht-net" d="M177 10H190L196 34H177M192 18H177M194 26H177M185 10L188 34M181 10L182 34"/><path class="ht-post" d="M177 34V10H190"/></g><g class="ht-ball"><g class="ht-ball-spin"><circle r="5" fill="#f04421"/><path d="M0 -2.4 2.3 -.7 1.4 2 -1.4 2 -2.3 -.7Z" fill="#ffd6c8"/><path d="M0 -2.4V-4.8M2.3 -.7 4.5 -1.5M1.4 2 2.7 4M-1.4 2 -2.7 4M-2.3 -.7 -4.5 -1.5" stroke="#ffd6c8" stroke-width=".55" fill="none"/></g></g>';
function loader(){
 const svg=document.createElementNS(svgNS,'svg');
 svg.setAttribute('class','ht-goal-loader');svg.setAttribute('viewBox','0 0 200 40');svg.setAttribute('aria-hidden','true');svg.setAttribute('focusable','false');
 svg.innerHTML=goalsMarkup;return svg;
}
const introGoal=loader();intro?.append(introGoal);
const marked=name=>performance.getEntriesByName(name,'mark').length>0;
let engine=marked('live:ready')?'ready':marked('live:start')?'loading':'idle';
let queued=false, active=null, first=true, docking=false, lastInput=0;
let requestCount=0;

function refresh(){if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;sync()})}}
try {
 new PerformanceObserver(list=>{
  for(const {name} of list.getEntries()){
   if(name==='live:ready')engine='ready';
   if(name==='live:start'&&engine!=='ready')engine='loading';
  }refresh();
 }).observe({type:'mark',buffered:true});
}catch{}

const visible=e=>!!e && e.isConnected && !e.closest('[hidden],.hidden,[inert]') && (e.checkVisibility?.({checkVisibilityCSS:true})??!!e.offsetParent);
const viewportVisible=e=>{if(!visible(e))return false;const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth};
function currentView(){
 const main=$('main:not([data-cortina]):not([hidden])',shell);
 return main?.querySelector('.view:not(.hidden)')||null;
}
// The brand animation is the exact, one-shot lossless WebP approved in the preview.
// Its native playback is independent of the data engine. The static SVG is the
// immediate fallback and final frame; the moving box has invariant dimensions.
let elasticUntil=0, elasticTimer=0;
function settleMark(){
 clearTimeout(elasticTimer);
 introLogo?.classList.remove('ht-elastic-playing');
}
function playMark(){
 if(!intro?.isConnected||docking||still.matches||!logoFrames?.naturalWidth)return;
 introLogo.classList.add('ht-elastic-playing');
 elasticUntil=performance.now()+820;
 performance.mark('motion:elastic:started');
 elasticTimer=setTimeout(settleMark,820);
}
if(logoFrames){
 if(logoFrames.complete)playMark();
 else logoFrames.addEventListener('load',playMark,{once:true});
}
function reveal(){
 if(docking||!intro?.isConnected)return;
 docking=true;
 const finish=()=>{if(!intro?.isConnected)return;settleMark();root.classList.remove('ht-motion-opening');intro.remove();performance.mark('motion:intro:ready')};
 if(still.matches||!introLogo||root.classList.contains('boot-error'))return finish();
 // On a warm load the real interface is already available; the decorative layer
 // is pointer-transparent and begins fading immediately. No data request waits.
 const remaining=Math.max(0,Math.min(820,elasticUntil-performance.now()));
 if(remaining>0)introBg?.animate([{opacity:1},{opacity:.14}],{duration:remaining,easing:'ease-out',fill:'forwards'});
 const dock=()=>{
  if(!intro.isConnected)return;
  settleMark();
  const dest=$('.halftime-brand .halftime-lockup',shell);
  if(!dest)return finish();
  // Single stable box: only translate and uniform-scale the approved mark.
  const a=introLogo.getBoundingClientRect(),b=dest.getBoundingClientRect();
  if(!(a.width&&b.width&&b.height))return finish();
  const matrix=new DOMMatrix(getComputedStyle(introLogo).transform==='none'?undefined:getComputedStyle(introLogo).transform);
  const baseX=a.left-matrix.e,baseY=a.top-matrix.f;
  const startTransform=`translate3d(${matrix.e}px,${matrix.f}px,0) scale(1,1)`;
  const endTransform=`translate3d(${b.left-baseX}px,${b.top-baseY}px,0) scale(${b.width/a.width},${b.height/a.height})`;
  const bgOpacity=introBg?getComputedStyle(introBg).opacity:'0';
  intro.classList.add('ht-docking');
  introLogo.style.transformOrigin='0 0';introLogo.style.transform=startTransform;
  // Cubic easing sampled to reproduce the approved continuous glide.
  const anim=introLogo.animate([{transform:startTransform},{transform:endTransform}],{duration:530,easing:'cubic-bezier(.42,0,.18,1)',fill:'forwards'});
  introBg?.animate([{opacity:bgOpacity},{opacity:0}],{duration:530,easing:'ease-in-out',fill:'forwards'});
  performance.mark('motion:intro:docking');
  anim.finished.then(finish,finish);
  setTimeout(finish,950);
 };
 if(remaining>0)setTimeout(dock,remaining);else dock();
}
function retry(show){
 const box=$('#uiFeedback'),button=$('.ui-retry');
 if(!show)return button?.remove();
 if(button||!box)return;
 const add=Object.assign(document.createElement('button'),{type:'button',className:'ui-retry',textContent:'Recarregar'});
 add.addEventListener('click',e=>{e.stopPropagation();location.reload()});box.append(add);
}

// Animate meaningful blocks independently; never animate offscreen rows or introduce layout shifts.
const seen=new WeakSet(), running=new WeakMap();
const blocks='.head,.market-tools,.club-toolbar,.market-summary,.panel,.candidate,.source-grid>article,.club-row,.player-hero,.profile-tabs,.profile-grid>*,tbody>tr,#boardResults>article,#sourceCoverage>*,#comparison>*,.board-grid>*,.board-layout>*,.pitch,.board-controls,.board-card,.market-chips';
function enter(view,full=false,added=[]){
 if(!view||still.matches)return;
 let list=[];
 if(full){
  list=[...view.querySelectorAll(blocks),...view.children].sort((a,b)=>a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING?-1:1);
 }else{
  for(const n of added)if(n.nodeType===1&&view.contains(n)){
   if(n.matches(blocks))list.push(n);
   list.push(...n.querySelectorAll(blocks));
  }
 }
 let filtered=[];
 for(const e of list){
  if(filtered.length>=12)break;
  if(e.matches('.ht-goal-loader,.skeleton,[data-carregando]')||!viewportVisible(e)||(!full&&seen.has(e)))continue;
  // Do not animate both a wrapper and its children. Keep the content groups separate.
  if(filtered.some(p=>p===e||p.contains(e)))continue;
  if(!e.matches('.head,.market-tools,.club-toolbar,.market-summary,.player-hero,.profile-tabs,.candidate,.club-row,tbody>tr') && [...e.querySelectorAll(blocks)].some(child=>child!==e&&viewportVisible(child)&&!child.matches('.skeleton,[data-carregando]')))continue;
  filtered.push(e);
 }
 filtered.forEach((e,i)=>{
  seen.add(e);running.get(e)?.cancel();
  const a=e.animate([{opacity:.42,transform:'translate3d(0,10px,0)'},{opacity:1,transform:'translate3d(0,-1px,0)',offset:.82},{opacity:1,transform:'translate3d(0,0,0)'}],{duration:230,delay:Math.min(i*35,140),easing:'cubic-bezier(.2,.65,.25,1)',fill:'backwards'});
  running.set(e,a);
 });
}
// Existing loading labels are kept for assistive technology, but the visual is the goal animation.
const pendingText=/^\s*(Carregando(?:\s|…|\.|$)|Procurando também fora dos filtros)/i;
const waitingSelectors='.empty-result,.panel,.incumbent-body p,.fora-filtros,#uiFeedback,#marketCount,#fillNote,#fillNote span,#fillNote p,#boardNote,#profileContent h1';
const textHosts=new Set(),skeletonHosts=new Set();
function isWaitingText(el){
 if(!visible(el))return false;
 // Only a leaf or a known status element, never a composite panel full of real data.
 const text=Array.from(el.childNodes).filter(n=>n.nodeType===3).map(n=>n.textContent).join('');
 return pendingText.test(text);
}
function manageText(){
 const candidates=[...document.querySelectorAll(waitingSelectors)];
 for(const el of textHosts)if(!el.isConnected||!isWaitingText(el)){
  el.classList.remove('ht-loading-text');el.querySelector(':scope > .ht-goal-loader')?.remove();textHosts.delete(el);
 }
 for(const el of candidates)if(isWaitingText(el)&&(!textHosts.has(el)||!el.querySelector(':scope > .ht-goal-loader'))){
  el.classList.add('ht-loading-text');el.append(loader());textHosts.add(el);
 }
}
function manageSkeleton(view){
 for(const el of skeletonHosts)if(!el.isConnected||!visible(el)){
  el.classList.remove('ht-motion-skeleton-host');el.querySelector(':scope > .ht-goal-loader')?.remove();skeletonHosts.delete(el);
 }
 // One animated mini-field per pending region; the remaining skeletons retain their native shimmer.
 const areas=[...document.querySelectorAll('[aria-busy=true], [data-carregando], main[data-cortina]')].filter(visible);
 const selected=new Set();
 for(const area of areas){
  const sk=area.matches('.skeleton')?area:area.querySelector('.skeleton');
  if(!sk||!visible(sk)||selected.has(sk))continue;
  if(sk.clientHeight<24||sk.clientWidth<75)continue;
  if([...selected].some(e=>area.contains(e)))continue;
  selected.add(sk);
 }
 for(const el of skeletonHosts)if(!selected.has(el)){el.classList.remove('ht-motion-skeleton-host');el.querySelector(':scope > .ht-goal-loader')?.remove();skeletonHosts.delete(el)}
 for(const el of selected)if(!skeletonHosts.has(el)){el.classList.add('ht-motion-skeleton-host');el.append(loader());skeletonHosts.add(el)}
}
const imgObserver=new IntersectionObserver(entries=>{
 for(const {target:e,isIntersecting} of entries){
  if(isIntersecting&&!e.complete)e.classList.add('ht-motion-img-pending');
  if(e.complete){e.classList.remove('ht-motion-img-pending');imgObserver.unobserve(e)}
 }
},{rootMargin:'0px'});
function images(parent=document){
 if(parent.matches?.('img'))imgObserver.observe(parent);
 for(const e of parent.querySelectorAll?.('img')||[])if(!e.complete)imgObserver.observe(e);
}
function doneImage(e){if(e.target instanceof HTMLImageElement){e.target.classList.remove('ht-motion-img-pending');imgObserver.unobserve(e.target)}}
document.addEventListener('load',doneImage,true);document.addEventListener('error',doneImage,true);

let newNodes=[];
const observer=new MutationObserver(records=>{
 for(const m of records)if(m.type==='childList'){
  for(const n of m.addedNodes)if(n.nodeType===1&&!n.matches('.ht-goal-loader,.ui-progress')){newNodes.push(n);images(n)}
 }
 refresh()
});
observer.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['class','hidden','aria-busy','open']});
// These are presentation edits explicitly requested after the animation approval.
function requestedCleanup(){
 const notice=$('#board #fillNote p.fora-lista');
 const club=$('#clubSelect'),season=$('#clubSeason'),panel=$('#clubPanel');
 const applies=notice&&panel&&club?.value===$('#boardClub')?.value&&['2026','official','snapshot'].includes(season?.value);
 const old=panel?.querySelector(':scope > .ht-club-roster-notice');
 if(!applies){old?.remove()}
 else if(!old||old.textContent!==notice.textContent){
  old?.remove();
  const copy=notice.cloneNode(true);
  copy.className='ht-club-roster-notice';
  const head=panel.querySelector(':scope > .club-head');
  if(head)head.after(copy);else panel.prepend(copy);
 }
 // Do not alter the roster or the original warning text; it is shown only in Clubes.
 const hint=$('#board #slotHint');
 if(hint&&/ · fora da lista de /.test(hint.textContent))hint.textContent=hint.textContent.replace(/ · fora da lista de .*$/,'');
 for(const slot of document.querySelectorAll('#board #slots [aria-label*=", fora da lista do clube de "]')){
  slot.setAttribute('aria-label',slot.getAttribute('aria-label').split(', fora da lista do clube de ')[0]);
 }
 // Keep the original reset behavior available within the filter dialog, without chips in the pages.
 const dialog=$('#filterDialog'),reset=dialog?.querySelector('.ht-filter-reset');
 const source=$('#boardChips .filter-reset,#marketChips .filter-reset');
 if(dialog?.open&&source&&!reset){const copy=source.cloneNode(true);copy.className='text-button ht-filter-reset';dialog.querySelector('#applyFilters')?.before(copy)}
 else if(reset&&(!source||!dialog?.open))reset.remove();
}

function sync(){
 const v=currentView(), key=v?.id, box=$('#uiFeedback'), failed=root.classList.contains('boot-error')||/^Falha/.test(box?.textContent||'');
 if(failed){engine='failed';reveal()}
 // A real usable shell, not the invisible engine handoff, triggers docking.
 if(v&&visible(v)){
  if(intro?.isConnected&&!docking)reveal();
  if(first||key!==active){active=key;first=false;enter(v,true)}else if(newNodes.length)enter(v,false,newNodes);
 }
 newNodes=[];
 manageText();manageSkeleton(v);retry(failed);requestedCleanup();
 const hasLocal=[...textHosts,...skeletonHosts].some(viewportVisible);
 const busy=!failed&&(engine==='loading'||requestCount>0||[...document.querySelectorAll('[aria-busy=true]')].some(visible));
 bar.classList.toggle('on',busy&&!hasLocal&&!intro?.isConnected);
 for(const tab of document.querySelectorAll('[data-nav]')){
  if(tab.classList.contains('nav-on')){if(tab.getAttribute('aria-current')!=='page')tab.setAttribute('aria-current','page')}
  else if(tab.hasAttribute('aria-current'))tab.removeAttribute('aria-current');
 }
 if(key)root.dataset.boot=key;
 // Retain accessible feedback; do not announce decorative motion.
}
for(const name of ['click','input','change','submit'])
 document.addEventListener(name,e=>{if(e.isTrusted||e.target?.closest?.('#shell')){lastInput=performance.now();refresh()}},true);
// Track foreground requests only. Background prefetch must not flicker a loading indicator.
const nativeFetch=window.fetch;
window.fetch=function(...args){
 const foreground=(performance.now()-lastInput<1200&&lastInput>0)||engine==='loading'||!!intro?.isConnected;
 if(foreground){requestCount++;refresh()}
 let req;
 try{req=nativeFetch.apply(this,args)}catch(e){if(foreground){requestCount--;refresh()}throw e}
 if(!foreground)return req;
 return req.finally(()=>{requestCount=Math.max(0,requestCount-1);refresh()});
};
images();
const viewport=window.visualViewport;
if(viewport){
 const field=()=>document.activeElement?.matches?.('input:not([type=checkbox],[type=radio],[type=range]),textarea')?document.activeElement:null;
 let open=false;
 const fit=()=>{const input=field(),now=Boolean(input)&&viewport.scale<1.05&&innerHeight-viewport.height>120;
  if(now)root.style.setProperty('--vvh',`${Math.round(viewport.height)}px`);
  if(now===open)return;open=now;root.classList.toggle('kb-open',now);if(now)input.scrollIntoView({block:'center'});
 };
 viewport.addEventListener('resize',fit);document.addEventListener('focusout',()=>setTimeout(fit,100));
}
// Safety net: boot errors always expose the real error state instead of a permanent overlay.
setTimeout(()=>{if(intro?.isConnected)reveal()},12000);
refresh();
