// Same loading/assembly treatment in the independent competitions explorer.
// All original DOM and data controls are kept.
const result=document.getElementById('results');
const reduce=matchMedia('(prefers-reduced-motion:reduce)');
const loader=()=>{
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
 svg.setAttribute('class','ht-goal-loader');svg.setAttribute('viewBox','0 0 200 40');svg.setAttribute('aria-hidden','true');svg.setAttribute('focusable','false');
 svg.innerHTML='<path class="ht-ground" d="M4 34H196"/><g class="ht-net-left"><path class="ht-net" d="M23 10H10L4 34H23M8 18H23M6 26H23M15 10L12 34M19 10L18 34"/><path class="ht-post" d="M23 34V10H10"/></g><g class="ht-net-right"><path class="ht-net" d="M177 10H190L196 34H177M192 18H177M194 26H177M185 10L188 34M181 10L182 34"/><path class="ht-post" d="M177 34V10H190"/></g><g class="ht-ball"><g class="ht-ball-spin"><circle r="5" fill="#f04421"/><path d="M0 -2.4 2.3 -.7 1.4 2 -1.4 2 -2.3 -.7Z" fill="#ffd6c8"/><path d="M0 -2.4V-4.8M2.3 -.7 4.5 -1.5M1.4 2 2.7 4M-1.4 2 -2.7 4M-2.3 -.7 -4.5 -1.5" stroke="#ffd6c8" stroke-width=".55" fill="none"/></g></g>';
 return svg;
};
if(result){
 const addLoading=el=>{if(!el.querySelector('.ht-goal-loader')){el.classList.add('ht-loading-text');el.append(loader())}};
 if(!result.hasChildNodes()){const el=document.createElement('div');el.className='empty';el.setAttribute('role','status');el.textContent='Carregando registros…';result.append(el);addLoading(el)}
 const seen=new WeakSet();
 const enter=el=>{
  if(reduce.matches||seen.has(el))return;seen.add(el);const r=el.getBoundingClientRect();
  if(r.height&&r.top<innerHeight&&r.bottom>0)el.animate([{opacity:.45,transform:'translateY(8px)'},{opacity:1,transform:'translateY(0)'}],{duration:220,easing:'ease-out'});
 };
 const imageObserver=new IntersectionObserver(es=>{for(const {target,isIntersecting} of es){if(isIntersecting&&!target.complete)target.classList.add('ht-motion-img-pending');if(target.complete)imageObserver.unobserve(target)}});
 const sync=()=>{
  const waiting=result.querySelector('.empty');
  if(waiting&&/^Carregando/.test(waiting.textContent))addLoading(waiting);
  else {
   if(waiting){waiting.classList.remove('ht-loading-text');waiting.querySelector('.ht-goal-loader')?.remove()}
   for(const e of [...result.querySelectorAll('tbody>tr,.result-card,.player-card'),...result.children].slice(0,18))enter(e);
  }
  result.querySelectorAll('img:not(.ht-motion-img-pending)').forEach(i=>{if(!i.complete)imageObserver.observe(i)});
 };
 const observer=new MutationObserver(sync);observer.observe(result,{subtree:true,childList:true,characterData:true});
 document.addEventListener('load',e=>{if(e.target instanceof HTMLImageElement)e.target.classList.remove('ht-motion-img-pending')},true);
 document.addEventListener('error',e=>{if(e.target instanceof HTMLImageElement)e.target.classList.remove('ht-motion-img-pending')},true);
 for(const el of document.querySelectorAll('main>.intro,main>.explore,main>.scope'))enter(el);
 sync();
}
