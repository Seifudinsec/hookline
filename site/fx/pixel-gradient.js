// Hookline's own background effect: a warped multi-stop gradient, cut into square cells, with film grain.
// It drifts slowly and its flow follows the page's scroll. One small WebGL program per element.
//
// Markup: <div class="pg" data-pg='{"colors":["#f7f5f2","#f0502a","#e8459a","#d08be8","#b7d2e5"],"cells":22,"angle":160}'></div>
// pause: a selector for where the pause button goes (default: the element's parent).
// res: render scale (0.5 for a smooth full-bleed gradient, the browser scales it up).
// bake: true draws one still frame and frees the WebGL context.
// Options: colors (2 to 6 hex stops), cells (blocks across the width; 0 = smooth), angle (degrees),
// warp (0 to 1.5), grain (0 to 0.2), speed (drift; 0 = still), scroll (how far the page's scroll moves the flow).
// Reduced motion, or no WebGL: a still frame, or the CSS gradient already on the element.

const VERT = `attribute vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }`;
const FRAG = `
precision highp float;
uniform vec2 res; uniform float t, scroll, cells, angle, warp, grain;
uniform vec3 c0, c1, c2, c3, c4, c5; uniform float n;
float hash(vec2 q){ return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 q){
  vec2 i = floor(q), f = fract(q); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
vec3 ramp(float x){
  x = clamp(x, 0.0, 1.0) * (n - 1.0);
  vec3 c = c0;
  c = mix(c, c1, clamp(x, 0.0, 1.0));
  c = mix(c, c2, clamp(x - 1.0, 0.0, 1.0));
  c = mix(c, c3, clamp(x - 2.0, 0.0, 1.0));
  c = mix(c, c4, clamp(x - 3.0, 0.0, 1.0));
  c = mix(c, c5, clamp(x - 4.0, 0.0, 1.0));
  return c;
}
void main(){
  vec2 uv = gl_FragCoord.xy / res;
  float aspect = res.x / res.y;
  if (cells > 0.5) {
    vec2 grid = vec2(cells, cells / aspect);
    uv = (floor(uv * grid) + 0.5) / grid;
  }
  vec2 q = vec2(uv.x * aspect, uv.y);
  float a = radians(angle) + scroll * 0.35;
  vec2 dir = vec2(cos(a), sin(a));
  float flow = t * 0.05 + scroll * 0.9;
  float w = (noise(q * 1.6 + vec2(flow, -flow * 0.6)) - 0.5) * warp
          + (noise(q * 3.1 - vec2(flow * 0.7, flow)) - 0.5) * warp * 0.45;
  float x = dot(q - vec2(aspect * 0.5, 0.5), dir) / (0.5 * (aspect * abs(dir.x) + abs(dir.y))) * 0.5 + 0.5 + w;
  vec3 col = ramp(x);
  col += (hash(gl_FragCoord.xy) - 0.5) * grain;  // fixed grain: a texture, not a flicker
  gl_FragColor = vec4(col, 1.0);
}`;

const hex = h => { const v = parseInt(h.replace('#', ''), 16); return [(v >> 16 & 255) / 255, (v >> 8 & 255) / 255, (v & 255) / 255]; };
const still = matchMedia('(prefers-reduced-motion: reduce)');

function mount(el) {
  const o = Object.assign({ colors: ['#f7f5f2', '#f0502a', '#e8459a', '#d08be8', '#b7d2e5'], cells: 22, angle: 160, warp: 0.55, grain: 0.07, speed: 1, scroll: 1, res: 1 }, JSON.parse(el.dataset.pg || '{}'));
  // on a <canvas> the gradient paints that canvas (a live one is the GL canvas, a baked one gets a 2D copy)
  const own = el.tagName === 'CANVAS';
  const cv = own && !o.bake ? el : document.createElement('canvas');
  cv.setAttribute('aria-hidden', 'true');
  const gl = cv.getContext('webgl', { antialias: false, premultipliedAlpha: false, preserveDrawingBuffer: !!o.bake });
  if (!gl) return;
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
  const pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, VERT)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FRAG)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const u = k => gl.getUniformLocation(pr, k);
  const cols = o.colors.slice(0, 6); while (cols.length < 6) cols.push(cols[cols.length - 1]);
  cols.forEach((c, i) => gl.uniform3fv(u('c' + i), hex(c)));
  gl.uniform1f(u('n'), Math.min(o.colors.length, 6));
  gl.uniform1f(u('cells'), o.cells); gl.uniform1f(u('angle'), o.angle); gl.uniform1f(u('warp'), o.warp); gl.uniform1f(u('grain'), o.grain);
  if (!own) el.appendChild(cv);
  el.classList.add('pg--live');

  let seen = false, paused = false, raf = 0, t0 = performance.now();
  const size = () => {
    const r = el.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2) * o.res;
    cv.width = Math.max(1, Math.round(r.width * d)); cv.height = Math.max(1, Math.round(r.height * d));
    gl.viewport(0, 0, cv.width, cv.height); gl.uniform2f(u('res'), cv.width, cv.height);
  };
  const progress = () => {
    const r = el.getBoundingClientRect();
    return Math.max(-1, Math.min(2, (innerHeight - r.top) / (innerHeight + r.height)));
  };
  const draw = now => {
    gl.uniform1f(u('t'), still.matches ? 0 : (now - t0) / 1000 * o.speed);
    gl.uniform1f(u('scroll'), still.matches ? 0 : progress() * o.scroll);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  const loop = now => { draw(now); raf = seen && !still.matches && !paused ? requestAnimationFrame(loop) : 0; };
  const start = () => { if (!raf) raf = requestAnimationFrame(loop); };
  if (!o.bake) new ResizeObserver(() => { size(); draw(performance.now()); }).observe(el);
  new IntersectionObserver(es => { seen = es[0].isIntersecting; if (seen) start(); }, { rootMargin: '100px' }).observe(el);
  still.addEventListener('change', () => { draw(performance.now()); start(); });
  size(); draw(performance.now());
  if (o.bake) {  // a still: draw once, keep the picture, give the WebGL context back
    if (own) { el.width = cv.width; el.height = cv.height; el.getContext('2d').drawImage(cv, 0, 0); }
    else { el.style.backgroundImage = `url(${cv.toDataURL('image/png')})`; el.style.backgroundSize = 'cover'; cv.remove(); } const lose = gl.getExtension('WEBGL_lose_context'); if (lose) lose.loseContext();
    return;
  }

  // anything moving past 5 s gets a pause button
  const host = (o.pause && document.querySelector(o.pause)) || el.parentElement;
  const btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'pg-pause'; btn.setAttribute('aria-label', 'Pause the background');
  btn.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.5v9M11 3.5v9"/></svg>';
  btn.addEventListener('click', () => {
    const p = paused = !paused;
    btn.setAttribute('aria-label', p ? 'Play the background' : 'Pause the background');
    btn.innerHTML = p ? '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.5l7 4.5-7 4.5z"/></svg>' : '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.5v9M11 3.5v9"/></svg>';
    if (!p) start();
  });
  if (!still.matches && o.speed > 0) host.appendChild(btn);
}

document.querySelectorAll('[data-pg]').forEach(mount);
