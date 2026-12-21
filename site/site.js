// Hookline: scripts shared by every page
// copy the install command; the button says so, and screen readers hear it
const said = Object.assign(document.createElement('span'), { className: 'visually-hidden' });
said.setAttribute('aria-live', 'polite'); document.body.append(said);
const tick = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.5l3 3 7-7"/></svg>';
document.querySelectorAll('.cmdbox__copy').forEach(b => {
  const icon = b.innerHTML;
  b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); } catch { const r = document.createRange(); r.selectNodeContents(b.previousElementSibling); getSelection().removeAllRanges(); getSelection().addRange(r); document.execCommand('copy'); }
    b.innerHTML = tick; b.classList.add('is-done'); said.textContent = 'Install command copied';
    setTimeout(() => { b.innerHTML = icon; b.classList.remove('is-done'); said.textContent = ''; }, 1800);
  });
});
// nav: the highlight slides to the word under the pointer, else to the section in view; the bar tightens once you scroll
const nav = document.querySelector('.nav'), bar = nav.querySelector('.nav__bar'), links = nav.querySelector('.nav__links'), glow = links.querySelector('.nav__glow');
const words = [...links.querySelectorAll(':scope > .nav__item > .nav__link')];
let here = null, hover = null;
const place = a => {
  if (!a) { glow.classList.remove('is-on'); return; }
  const r = a.getBoundingClientRect(), b = bar.getBoundingClientRect();
  const k = b.width / bar.offsetWidth || 1; // the bar is scaled once you scroll
  glow.style.width = r.width / k + 'px'; glow.style.transform = `translateX(${(r.left - b.left) / k}px)`; glow.classList.add('is-on');
};
words.forEach(a => { a.addEventListener('pointerenter', () => { hover = a; place(a); }); a.addEventListener('focus', () => place(a)); });
links.addEventListener('pointerleave', () => { hover = null; place(here); });
const byId = Object.fromEntries(words.filter(a => a.getAttribute('href').startsWith('#')).map(a => [a.getAttribute('href').slice(1), a]));
const page = words.find(a => a.getAttribute('aria-current') === 'page');
if (page) { here = page; page.classList.add('is-here'); requestAnimationFrame(() => place(page)); }
const spy = new IntersectionObserver(es => {
  for (const e of es) if (e.isIntersecting) {
    if (page) continue;
    here = byId[e.target.id] || null;
    words.forEach(a => a.classList.toggle('is-here', a === here));
    if (!hover) place(here);
  }
}, { rootMargin: '-45% 0px -50% 0px' });
document.querySelectorAll('main > section[id], footer[id]').forEach(s => spy.observe(s));
const top = document.querySelector('.hero');
if (top && !page) new IntersectionObserver(([e]) => { if (e.isIntersecting && e.intersectionRatio > .5) { here = null; words.forEach(a => a.classList.remove('is-here')); if (!hover) place(null); } }, { threshold: .5 }).observe(top);
const onScroll = () => nav.classList.toggle('is-scrolled', scrollY > 40);
addEventListener('scroll', onScroll, { passive: true }); onScroll();
addEventListener('resize', () => place(hover || here));
bar.addEventListener('transitionend', e => { if (e.target === bar) place(hover || here); });

// hero window: the job moves along the team one step at a time, waits on you, then starts again
const win = document.querySelector('.hero__window');
if (win) {
  const rows = [...win.querySelectorAll('.jobline li:not(.jobline__h)')], said = [...win.querySelectorAll('.d-role, .d-yours')];
  const at = el => +getComputedStyle(el).getPropertyValue('--i');
  const show = k => {
    rows.forEach(r => { const i = at(r); r.classList.toggle('is-on', i < k); r.classList.toggle('is-now', i === k); });
    said.forEach(m => m.classList.toggle('is-on', at(m) <= k));
  };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) show(5);
  else {
    win.classList.add('js-jobline');
    let k = 0, held = 0; show(0);
    setInterval(() => {
      if (document.hidden) return;
      if (k < 5) show(++k);
      else if (++held > 4) { k = 0; held = 0; show(0); }
    }, 1300);
  }
}
