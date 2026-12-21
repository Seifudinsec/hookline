// Hookline's wordmark: the two o's are eyes. They follow the pointer, glance about when it rests,
// and blink now and then. Markup: <span data-eyes="600">Hookline</span> (the number is the font weight).
// The eyes are drawn to the measured "o" of Instrument Sans: ink 54.4 x 53 units of a 59.7 advance
// per 100 units of type, so they sit on the baseline like the letters they replace.

const still = matchMedia('(prefers-reduced-motion: reduce)');
const NS = 'http://www.w3.org/2000/svg';

function eye(weight, raised) {
  const stroke = weight >= 600 ? 12.4 : 10.4;            // the o's stroke at that weight
  const rx = 27.2 - stroke / 2, ry = 26.5 - stroke / 2;  // the ring's centre line
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('viewBox', '0 0 59.7 53');
  svg.setAttribute('class', 'eye');
  svg.innerHTML = `<ellipse cx="29.87" cy="26.5" rx="${rx}" ry="${ry}" style="fill: var(--eye-fill, none)" stroke="currentColor" stroke-width="${stroke}"/>`
    + `<g class="eye__lid"><circle class="eye__pupil" cx="29.87" cy="26.5" r="${weight >= 600 ? 8.2 : 7.4}" style="fill: var(--eye-pupil, currentColor)"/></g>`;
  // a brow in the gap above the o, where the H, k and l rise higher; the second one sits raised
  const lift = raised ? 3.5 : 0, bw = stroke * 0.62;
  svg.insertAdjacentHTML('afterbegin', `<path class="eye__brow" d="M15 ${-9.5 - lift * 0.3} Q30 ${-15.5 - lift * 1.3} 45 ${-9.5 - lift}" fill="none" stroke="currentColor" stroke-width="${bw}" stroke-linecap="round"/>`);
  svg.dataset.travel = String(Math.min(rx, ry) - stroke / 2 - (weight >= 600 ? 8.2 : 7.4) - 2.2);
  return svg;
}

function mount(el) {
  const weight = Number(el.dataset.eyes) || 600;
  const word = el.textContent.trim();
  const at = word.toLowerCase().indexOf('oo');
  if (at < 0) return;
  el.textContent = '';
  const shown = document.createElement('span');
  shown.className = 'eyes__word';
  shown.setAttribute('aria-hidden', 'true');
  shown.append(word.slice(0, at), eye(weight, false), eye(weight, true), word.slice(at + 2));
  const said = document.createElement('span');
  said.className = 'visually-hidden';
  said.textContent = word;
  el.append(shown, said);
  el.classList.add('eyes--live');

  const eyes = [...shown.querySelectorAll('.eye')];
  let tx = 0, ty = 0, cx = 0, cy = 0, raf = 0, rested = 0;
  const lookAt = (x, y) => {
    const r = shown.getBoundingClientRect();
    const dx = x - (r.left + r.width * 0.3), dy = y - (r.top + r.height * 0.5);
    const d = Math.hypot(dx, dy) || 1, reach = Math.min(1, d / 240);
    tx = dx / d * reach; ty = dy / d * reach;
    rested = performance.now();
    if (!raf) raf = requestAnimationFrame(step);
  };
  const step = () => {
    cx += (tx - cx) * 0.18; cy += (ty - cy) * 0.18;
    for (const e of eyes) {
      const t = Number(e.dataset.travel);
      e.querySelector('.eye__pupil').setAttribute('transform', `translate(${(cx * t).toFixed(2)} ${(cy * t).toFixed(2)})`);
      e.querySelector('.eye__brow').setAttribute('transform', `translate(0 ${(Math.min(0, cy) * 4).toFixed(2)})`);  // looking up lifts the brows
    }
    raf = Math.abs(tx - cx) + Math.abs(ty - cy) > 0.002 ? requestAnimationFrame(step) : 0;
  };
  addEventListener('pointermove', e => lookAt(e.clientX, e.clientY), { passive: true });

  // resting: a glance to one side now and then, and a blink
  const idle = () => {
    if (!still.matches && document.visibilityState === 'visible') {
      const r = shown.getBoundingClientRect();
      const onScreen = r.bottom > 0 && r.top < innerHeight;
      if (onScreen && performance.now() - rested > 2500 && Math.random() < 0.5) {
        tx = (Math.random() - 0.5) * 1.6; ty = (Math.random() - 0.3) * 0.8;
        if (!raf) raf = requestAnimationFrame(step);
      }
      if (onScreen) { shown.classList.add('eyes--blink'); setTimeout(() => shown.classList.remove('eyes--blink'), 140); }
    }
    setTimeout(idle, 2600 + Math.random() * 3400);
  };
  setTimeout(idle, 1800 + Math.random() * 2000);
}

document.querySelectorAll('[data-eyes]').forEach(mount);
