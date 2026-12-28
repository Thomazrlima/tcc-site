// Camada de interface: progresso, transições, falhas e teclado virtual.
// Só observa o DOM e as marcas de performance; não conhece o estado do shell nem do motor.
const root = document.documentElement;
const $ = (s, p = document) => p.querySelector(s);
const shell = $('#shell');
const still = matchMedia('(prefers-reduced-motion:reduce)');

// ---------- Progresso ----------
const bar = Object.assign(document.createElement('div'), { className: 'ui-progress' });
bar.setAttribute('aria-hidden', 'true');
document.body.append(bar);

const marked = name => performance.getEntriesByName(name, 'mark').length > 0;
let engine = marked('live:ready') ? 'ready' : marked('live:start') ? 'loading' : 'idle';
let queued = false;

const refresh = () => {
  if (queued) return;
  queued = true;
  queueMicrotask(() => { queued = false; sync(); });
};

try {
  new PerformanceObserver(list => {
    for (const { name } of list.getEntries()) {
      if (name === 'live:ready') engine = 'ready';
      else if (name === 'live:start' && engine === 'idle') engine = 'loading';
    }
    refresh();
  }).observe({ type: 'mark', buffered: true });
} catch { /* sem PerformanceObserver, aria-busy continua valendo */ }

// ---------- Estado visível ----------
let current = $('.view:not(.hidden)')?.id;
let revealed = !$('main')?.hidden;

function enter(view) {
  if (!view || still.matches) return;
  view.classList.remove('view-enter', 'view-detail');
  view.classList.toggle('view-detail', view.id === 'profile');
  view.classList.add('view-enter');
}
document.addEventListener('animationend', e => {
  if (e.target.classList?.contains('view-enter')) e.target.classList.remove('view-enter', 'view-detail');
});

function sync() {
  const main = $('main');
  const view = $('.view:not(.hidden)');
  const failed = /^Falha/.test($('#uiFeedback')?.textContent || '');
  if (failed) engine = 'failed';
  const busy = !failed && (engine === 'loading' || [...document.querySelectorAll('[aria-busy=true]')].some(e => e.checkVisibility?.() ?? e.offsetParent));
  bar.classList.toggle('on', busy);
  retry(failed);
  if (!busy || engine !== 'loading') for (const e of document.querySelectorAll('.ui-pending')) { e.classList.remove('ui-pending'); e.removeAttribute('aria-busy'); }

  // A tela inicial não anima ao substituir o esqueleto, nem quando o motor redesenha a mesma aba.
  const next = window.startView && main?.hidden ? window.startView : view?.id;
  if (next && next !== current) {
    current = next;
    root.dataset.boot = next;
    if (revealed && !main.hidden) enter(view);
  }
  if (!main?.hidden) revealed = true;
  for (const tab of document.querySelectorAll('[data-nav]')) {
    if (tab.classList.contains('nav-on')) tab.setAttribute('aria-current', 'page');
    else tab.removeAttribute('aria-current');
  }
}

function retry(show) {
  const box = $('#uiFeedback');
  const button = $('.ui-retry');
  if (!show) return button?.remove();
  if (button || !box) return;
  const add = Object.assign(document.createElement('button'), { type: 'button', className: 'ui-retry', textContent: 'Recarregar' });
  add.addEventListener('click', e => { e.stopPropagation(); location.reload(); });
  box.append(add);
}

// O shell é redesenhado por inteiro quando o motor assume; só #shell é estável.
const notices = new MutationObserver(refresh);
const watchNotices = () => {
  const box = $('#uiFeedback');
  if (box) notices.observe(box, { childList: true, characterData: true, subtree: true });
};
new MutationObserver(refresh).observe(shell, { subtree: true, attributes: true, attributeFilter: ['class', 'hidden', 'aria-busy'] });
new MutationObserver(() => { watchNotices(); refresh(); }).observe(shell, { childList: true });
watchNotices();

// ---------- Resposta imediata ao toque enquanto o motor carrega ----------
document.addEventListener('click', e => {
  const target = e.target.closest?.('[data-profile],.view button');
  if (!target || engine === 'ready') return;
  // Se o toque já resolveu algo na tela, não há o que sinalizar.
  setTimeout(() => {
    if (engine !== 'loading' || !target.isConnected) return;
    target.classList.add('ui-pending');
    target.setAttribute('aria-busy', 'true');
  }, 60);
}, true);

// ---------- Teclado virtual ----------
const viewport = window.visualViewport;
if (viewport) {
  const field = () => document.activeElement?.matches?.('input:not([type=checkbox],[type=radio],[type=range]),textarea') ? document.activeElement : null;
  let open = false;
  const fit = () => {
    const input = field();
    const now = Boolean(input) && viewport.scale < 1.05 && innerHeight - viewport.height > 120;
    if (now) root.style.setProperty('--vvh', `${Math.round(viewport.height)}px`);
    if (now === open) return;
    open = now;
    root.classList.toggle('kb-open', now);
    if (now) input.scrollIntoView({ block: 'center' });
  };
  viewport.addEventListener('resize', fit);
  document.addEventListener('focusout', () => setTimeout(fit, 100));
}

sync();
