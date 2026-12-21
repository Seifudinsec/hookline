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
    let k = 0, held = 0, t = 0; show(0);
    const tick = () => {
      if (document.hidden) return;
      if (k < 5) show(++k);
      else if (++held > 4) { k = 0; held = 0; show(0); }
    };
    // only while it's on screen; it carries on from where it paused
    new IntersectionObserver(([e]) => { clearInterval(t); if (e.isIntersecting) t = setInterval(tick, 1300); }, { threshold: .2 }).observe(win);
  }
}

// the team: a relay that follows one LinkedIn post through the roles, only while it's on screen
const roles = document.querySelector('.roles');
if (roles && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const say = roles.querySelector('[data-now]'), card = c => roles.querySelector(`[data-role="${c}"]`);
  const path = [['FD', 'Front door: three quick questions about the launch'], ['ST', 'Strategist: who it\u2019s for and the one message'], ['RE', 'Researcher: a dated source for every claim'], ['PL', 'Planner: four weeks of posts, with one test'], ['CO', 'Copywriter: the posts and the launch email'], ['SC', 'Scriptwriter: a 45-second video script and its brief'], ['DE', 'Designer: the carousel, slide by slide'], ['CR', 'Critic: checks every piece, sends two back'], ['', 'Your turn: approve, edit or reject'], ['AN', 'Analyst: a week later, your results become lessons']];
  let k = -1, t = null;
  const tick = () => {
    k = (k + 1) % (path.length + 1);
    roles.querySelectorAll('.role').forEach(r => r.classList.remove('is-now', 'is-done'));
    if (k === path.length) { roles.classList.remove('is-playing'); say.textContent = 'Follow one job: a product launch campaign'; return; }
    roles.classList.add('is-playing');
    path.slice(0, k).forEach(([c]) => c && card(c).classList.add('is-done'));
    const [c, text] = path[k]; if (c) card(c).classList.add('is-now');
    say.textContent = text;
  };
  new IntersectionObserver(([e]) => { clearInterval(t); if (e.isIntersecting) t = setInterval(() => !document.hidden && tick(), 1800); }, { threshold: .25 }).observe(roles);
}

// install windows: each plays its lines in order, holds, then starts again
const seqs = [...document.querySelectorAll('[data-seq]')];
const cycle = Math.max(...seqs.map(b => Math.max(...[...b.querySelectorAll('[data-s]')].map(x => +x.dataset.s)))) + 4; // one length for all, so they restart together
seqs.forEach((box, n) => {
  const bits = [...box.querySelectorAll('[data-s]')];
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  box.classList.add('js-seq');
  let k = -1, t = null;
  const step = () => { k = k >= cycle ? -1 : k + 1; bits.forEach(b => b.classList.toggle('is-on', +b.dataset.s <= k)); };
  new IntersectionObserver(([e]) => { clearInterval(t); if (e.isIntersecting) { setTimeout(step, n * 350); t = setInterval(() => !document.hidden && step(), 850); } }, { threshold: .3 }).observe(box);
});

// the learning loop: its 7 s cycle starts from the top when you reach it and rests off screen
const loop = document.querySelector('.loop');
if (loop && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting) { loop.classList.add('is-reset'); void loop.offsetWidth; loop.classList.remove('is-reset'); loop.classList.add('is-live'); }
    else loop.classList.remove('is-live');
  }, { threshold: .35 }).observe(loop);
}
