// Homepage "Toskr and NVIDIA" stage: green particle field, router diagram, and the scroll button.
(() => {
'use strict';
const sec = document.getElementById('nvidia'); if (!sec) return;
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
const DPR = Math.min(devicePixelRatio || 1, 2), rnd = Math.random, TAU = Math.PI * 2;
const field = sec.querySelector('.nv-field'), flow = sec.querySelector('.nv-flow canvas');
const chip = sec.querySelector('.nv-chip');
const f = field.getContext('2d'), g = flow.getContext('2d'), c = chip.getContext('2d');
let cw, ch, tiltX = 0, tiltY = 0;
let W, H, w, h, dots = [], sparks = [], rings = [], visible = false, raf = 0;
const mouse = { x: -1e4, y: -1e4 };

function size() {
  W = field.clientWidth; H = field.clientHeight; field.width = W * DPR; field.height = H * DPR; f.setTransform(DPR, 0, 0, DPR, 0, 0);
  w = flow.clientWidth; h = flow.clientHeight; flow.width = w * DPR; flow.height = h * DPR; g.setTransform(DPR, 0, 0, DPR, 0, 0);
  cw = chip.clientWidth; ch = chip.clientHeight; chip.width = cw * DPR; chip.height = ch * DPR; c.setTransform(DPR, 0, 0, DPR, 0, 0);
  const n = Math.round(Math.min(170, W * H / 9000));
  dots = Array.from({ length: n }, () => ({ x: rnd() * W, y: rnd() * H, vx: (rnd() - .5) * .5, vy: -.15 - rnd() * .5, r: .8 + rnd() * 2.2 }));
}
function burst(x, y, n) {
  rings.push({ x, y, r: 10 });
  for (let i = 0; i < n; i++) { const a = rnd() * TAU, v = 2 + rnd() * 11; sparks.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 1 }); }
}
function drawField() {
  f.clearRect(0, 0, W, H); f.globalCompositeOperation = 'lighter';
  for (const d of dots) {
    const dx = d.x - mouse.x, dy = d.y - mouse.y, m = Math.hypot(dx, dy);
    if (m < 140 && m) { d.x += dx / m * (140 - m) * .05; d.y += dy / m * (140 - m) * .05; }
    d.x = (d.x + d.vx + W) % W; d.y = (d.y + d.vy + H) % H;
    f.fillStyle = '#b6ff3b'; f.globalAlpha = .75; f.beginPath(); f.arc(d.x, d.y, d.r, 0, TAU); f.fill();
  }
  f.lineWidth = 1; f.strokeStyle = '#76b900';
  for (let i = 0; i < dots.length; i++) for (let j = i + 1; j < dots.length; j++) {
    const a = dots[i], b = dots[j], d = Math.hypot(a.x - b.x, a.y - b.y);
    if (d < 120) { f.globalAlpha = (1 - d / 120) * .45; f.beginPath(); f.moveTo(a.x, a.y); f.lineTo(b.x, b.y); f.stroke(); }
  }
  sparks = sparks.filter((s) => s.life > 0);
  for (const s of sparks) { s.x += s.vx; s.y += s.vy; s.vx *= .96; s.vy = s.vy * .96 + .05; s.life -= .014; f.globalAlpha = Math.max(0, s.life); f.fillStyle = rnd() < .2 ? '#fff' : '#b6ff3b'; f.fillRect(s.x, s.y, 3, 3); }
  rings = rings.filter((r) => r.r < 700);
  for (const r of rings) { r.r += 14; f.globalAlpha = 1 - r.r / 700; f.strokeStyle = '#b6ff3b'; f.lineWidth = 3; f.beginPath(); f.arc(r.x, r.y, r.r, 0, TAU); f.stroke(); }
  f.globalAlpha = 1;
}

/* 3D graphics chip: slowly turns, leans toward the pointer, with data pulsing in along its traces. */
const TRACES = [];
for (let side = 0; side < 4; side++) for (let k = -4; k <= 4; k++) {
  const off = k * .2, bend = (k * .11) + (rnd() - .5) * .12, len = 1.55 + rnd() * .55;
  const pts = [[off, 1], [off, 1.2], [off + bend, 1.42], [off + bend, len]];
  const turn = (p) => side === 0 ? [p[0], p[1]] : side === 1 ? [p[1], -p[0]] : side === 2 ? [-p[0], -p[1]] : [-p[1], p[0]];
  TRACES.push({ pts: pts.map(turn), seed: rnd(), speed: .25 + rnd() * .45 });
}
function drawChip(t) {
  c.clearRect(0, 0, cw, ch);
  const cx = cw / 2, cy = ch * .47, S = Math.min(cw, ch * 1.15) * .2;
  const b = chip.getBoundingClientRect(), near = mouse.x > -1e3;
  const fr = field.getBoundingClientRect(), mx = mouse.x + fr.left - (b.left + cx), my = mouse.y + fr.top - (b.top + cy);
  tiltY += ((near ? Math.max(-1, Math.min(1, mx / 600)) * .5 : 0) - tiltY) * .06;
  tiltX += ((near ? Math.max(-1, Math.min(1, my / 500)) * .28 : 0) - tiltX) * .06;
  const spin = .78 + Math.sin(t * .35) * .4 + tiltY, pitch = .98 + Math.sin(t * .5) * .06 - tiltX, bob = Math.sin(t * 1.1) * 6;
  const P = (x, y, z) => {
    const rx = x * Math.cos(spin) - y * Math.sin(spin), ry = x * Math.sin(spin) + y * Math.cos(spin);
    const yy = ry * Math.cos(pitch) - z * Math.sin(pitch), depth = ry * Math.sin(pitch) + z * Math.cos(pitch), k = 4.6 / (4.6 - depth);
    return [cx + rx * S * k, cy + yy * S * k + bob];
  };
  const poly = (pts, fill, stroke, lw, blur) => {
    c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); c.closePath();
    c.shadowColor = '#8ed61f'; c.shadowBlur = blur || 0;
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (stroke) { c.strokeStyle = stroke; c.lineWidth = lw; c.stroke(); }
    c.shadowBlur = 0;
  };
  const square = (r, z) => [P(-r, -r, z), P(r, -r, z), P(r, r, z), P(-r, r, z)];
  const halo = c.createRadialGradient(cx, cy, 0, cx, cy, S * 2.7);
  halo.addColorStop(0, 'rgb(142 214 31 / .45)'); halo.addColorStop(.5, 'rgb(118 185 0 / .12)'); halo.addColorStop(1, 'transparent');
  c.fillStyle = halo; c.fillRect(0, 0, cw, ch);
  c.globalCompositeOperation = 'lighter';
  for (const tr of TRACES) {
    const pts = tr.pts.map(([x, y]) => P(x, y, -.12));
    c.strokeStyle = 'rgb(118 185 0 / .45)'; c.lineWidth = 1.2; c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(...p) : c.moveTo(...p))); c.stroke();
    c.fillStyle = '#76b900'; c.beginPath(); c.arc(...pts[3], 2.4, 0, TAU); c.fill();
    const u = 1 - ((t * tr.speed + tr.seed) % 1);
    for (let j = 0; j < 9; j++) {
      const v = Math.min(1, u + j * .022) * 3, i = Math.min(2, Math.floor(v)), m = v - i;
      c.globalAlpha = 1 - j / 9; c.fillStyle = j ? '#b6ff3b' : '#fff';
      c.beginPath(); c.arc(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * m, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * m, 2.8 - j * .22, 0, TAU); c.fill();
    }
    c.globalAlpha = 1;
  }
  c.globalCompositeOperation = 'source-over';
  poly(square(1, -.12), '#0b1604', '#76b900', 1.5, 30);
  poly(square(1, .06), 'rgb(14 30 5 / .96)', '#b6ff3b', 2, 18);
  for (let k = -5; k <= 5; k++) { const q = k * .165; [[q, .9], [q, -.9], [.9, q], [-.9, q]].forEach(([x, y]) => { c.fillStyle = '#8ed61f'; c.beginPath(); c.arc(...P(x, y, .07), 1.8, 0, TAU); c.fill(); }); }
  const pulse = .5 + .5 * Math.sin(t * 2.6);
  poly(square(.62, .2), '#162c07', '#b6ff3b', 2.5, 34 + pulse * 40);
  const N = 6, cell = 1.04 / N;
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
    const x = -.52 + i * cell, y = -.52 + j * cell, a = Math.max(0, Math.sin(t * 3 - (i + j) * .75)) ** 3;
    poly([P(x + .015, y + .015, .21), P(x + cell - .015, y + .015, .21), P(x + cell - .015, y + cell - .015, .21), P(x + .015, y + cell - .015, .21)], `rgb(182 255 59 / ${.1 + a * .75})`);
  }
  const [lx, ly] = P(0, 0, .23);
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.shadowColor = '#000'; c.shadowBlur = 14;
  c.fillStyle = '#fff'; c.font = `700 ${Math.round(S * .42)}px "Hanken Grotesk", sans-serif`; c.fillText('RTX', lx, ly); c.shadowBlur = 0;
  c.fillStyle = '#b6ff3b'; c.font = '600 11px "Hanken Grotesk", sans-serif'; c.fillText('LOCAL INFERENCE  \u00b7  IN THE BUILD', cx, ch - 14);
}

/* A moving perspective floor under the diagram. */
function drawFloor(t) {
  const top = h * .56; g.lineWidth = 1;
  for (let i = -14; i <= 14; i++) { g.strokeStyle = 'rgb(118 185 0 / .16)'; g.beginPath(); g.moveTo(w / 2 + i * w * .018, top); g.lineTo(w / 2 + i * w * .12, h); g.stroke(); }
  for (let k = 0; k < 10; k++) { const u = ((k + (t * .7) % 1) / 10) ** 2.2, y = top + (h - top) * u; g.strokeStyle = `rgb(118 185 0 / ${.04 + u * .3})`; g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
}

/* Diagram: a request goes into the router, then out to one of three places. Status words match the cards below. */
const OUT = [['NVIDIA API · Nemotron', 'Built'], ['Local RTX · CUDA', 'In the build'], ['Nemotron on the desktop', 'Planned']];
const bez = (a, b, c, d, t) => { const u = 1 - t; return u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d; };
function paths() {
  const tall = w < 700;
  const core = tall ? [w / 2, h * .4] : [w * .47, h / 2], start = tall ? [w / 2, h * .1] : [w * .11, h / 2];
  const ends = OUT.map((_, i) => tall ? [w / 2, h * (.63 + i * .13)] : [w * .82, h * (.2 + i * .3)]);
  const curve = (p, q) => tall ? [p, [p[0], (p[1] + q[1]) / 2], [q[0], (p[1] + q[1]) / 2], q] : [p, [(p[0] + q[0]) / 2, p[1]], [(p[0] + q[0]) / 2, q[1]], q];
  return { tall, core, start, ends, lines: [curve(start, core), ...ends.map((e) => curve(core, e))] };
}
function box(x, y, bw, bh, title, sub, hot) {
  g.fillStyle = '#0a1504'; g.strokeStyle = hot ? '#b6ff3b' : 'rgb(118 185 0 / .6)'; g.lineWidth = hot ? 2 : 1; g.shadowColor = '#76b900'; g.shadowBlur = hot ? 38 : 14;
  g.beginPath(); g.roundRect(x - bw / 2, y - bh / 2, bw, bh, 14); g.fill(); g.stroke(); g.shadowBlur = 0;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#fff'; g.font = '700 15px "Hanken Grotesk", sans-serif'; g.fillText(title, x, y - (sub ? 9 : 0), bw - 14);
  if (sub) { g.fillStyle = '#b6ff3b'; g.font = '600 11px "Hanken Grotesk", sans-serif'; g.fillText(sub.toUpperCase(), x, y + 12, bw - 14); }
}
function drawFlow(t) {
  g.clearRect(0, 0, w, h);
  const { tall, core, start, ends, lines } = paths(), live = Math.floor(t / 1.8) % 3;
  drawFloor(t);
  g.globalCompositeOperation = 'lighter';
  lines.forEach((l, i) => {
    const on = i === 0 || i - 1 === live;
    g.strokeStyle = on ? 'rgb(182 255 59 / .5)' : 'rgb(118 185 0 / .22)'; g.lineWidth = on ? 2 : 1;
    g.beginPath(); g.moveTo(...l[0]); g.bezierCurveTo(...l[1], ...l[2], ...l[3]); g.stroke();
    const n = on ? 46 : 12;
    for (let k = 0; k < n; k++) {
      const u = (t * (on ? .42 : .18) + k / n + i * .13) % 1, wob = Math.sin(k * 7.3 + t * 3) * (on ? 9 : 4) * Math.sin(u * Math.PI);
      const x = bez(l[0][0], l[1][0], l[2][0], l[3][0], u) + (tall ? wob : 0), y = bez(l[0][1], l[1][1], l[2][1], l[3][1], u) + (tall ? 0 : wob);
      g.fillStyle = k % 9 ? '#b6ff3b' : '#fff'; g.globalAlpha = on ? .95 : .5; g.beginPath(); g.arc(x, y, on ? 1.4 + (k % 4) * .7 : 1.5, 0, TAU); g.fill();
    }
    g.globalAlpha = 1;
  });
  const [cx, cy] = core, R = tall ? 56 : 82;
  const glow = g.createRadialGradient(cx, cy, 0, cx, cy, R * 2.2); glow.addColorStop(0, 'rgb(182 255 59 / .7)'); glow.addColorStop(.35, 'rgb(118 185 0 / .28)'); glow.addColorStop(1, 'transparent');
  g.fillStyle = glow; g.beginPath(); g.arc(cx, cy, R * 2.2, 0, TAU); g.fill();
  [[R, .9, 3], [R * 1.25, -.6, 2], [R * 1.55, .35, 1]].forEach(([r, sp, lw], i) => {
    g.strokeStyle = '#b6ff3b'; g.lineWidth = lw; g.globalAlpha = .85 - i * .2;
    for (let k = 0; k < 3; k++) { const a = t * sp + k * TAU / 3; g.beginPath(); g.arc(cx, cy, r, a, a + 1.35); g.stroke(); }
  });
  g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  box(cx, cy, tall ? 130 : 170, 66, 'Toskr', 'Model router', true);
  box(start[0], start[1], 150, 52, 'Your request', '', false);
  ends.forEach((e, i) => box(e[0], e[1], tall ? Math.min(280, w - 30) : Math.min(250, w * .3), 62, OUT[i][0], OUT[i][1], i === live));
}

function frame(ms) { drawField(); drawChip(ms / 1000); drawFlow(ms / 1000); raf = visible && !REDUCED ? requestAnimationFrame(frame) : 0; }
function run() { if (!raf) raf = requestAnimationFrame(frame); }
size(); run();
addEventListener('resize', () => { size(); run(); });
if (document.fonts) document.fonts.ready.then(run);
new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) run(); }).observe(sec);
sec.addEventListener('pointermove', (e) => { const b = field.getBoundingClientRect(); mouse.x = e.clientX - b.left; mouse.y = e.clientY - b.top; });
sec.addEventListener('pointerleave', () => { mouse.x = mouse.y = -1e4; });
sec.addEventListener('pointerdown', (e) => { if (REDUCED) return; const b = field.getBoundingClientRect(); burst(e.clientX - b.left, e.clientY - b.top, 90); });

// Fire a burst the first time the section arrives on screen.
new IntersectionObserver(([e], o) => { if (!e.isIntersecting || REDUCED) return; o.disconnect(); burst(W / 2, 230, 320); }, { rootMargin: '0px 0px -60% 0px' }).observe(sec);

const btn = document.querySelector('.deck-banner');
if (btn) btn.addEventListener('click', (e) => { e.preventDefault(); sec.scrollIntoView({ behavior: REDUCED ? 'auto' : 'smooth' }); history.replaceState(null, '', '#nvidia'); });
/* Comets of light orbiting the top button, shedding the odd spark; they speed up on hover. */
if (!REDUCED) document.querySelectorAll('.deck-wrap').forEach((wrap) => {
  const orbit = wrap.querySelector('.deck-orbit'), btn = wrap.querySelector('.deck-banner');
  const o = orbit.getContext('2d'), M = 44;
  let ow = 0, oh = 0, pos = 0, last = 0, speed = 190, hot = false, embers = [];
  const point = (d) => { // a point d pixels along the pill's outline
    const bw = btn.offsetWidth + 6, bh = btn.offsetHeight + 6, r = bh / 2, s = bw - bh, arc = Math.PI * r, L = 2 * s + 2 * arc;
    d = ((d % L) + L) % L;
    const x0 = M - 3 + r, x1 = x0 + s, y = M - 3 + r;
    if (d < s) return [x0 + d, y - r, L];
    if (d < s + arc) { const a = -Math.PI / 2 + (d - s) / r; return [x1 + Math.cos(a) * r, y + Math.sin(a) * r, L]; }
    if (d < 2 * s + arc) return [x1 - (d - s - arc), y + r, L];
    const a = Math.PI / 2 + (d - 2 * s - arc) / r; return [x0 + Math.cos(a) * r, y + Math.sin(a) * r, L];
  };
  const step = (ms) => {
    requestAnimationFrame(step);
    const dt = Math.min(.05, (ms - last) / 1000 || 0); last = ms;
    const vr = wrap.getBoundingClientRect(); if (vr.bottom < -60 || vr.top > innerHeight + 60) return;
    if (ow !== orbit.clientWidth || oh !== orbit.clientHeight) { ow = orbit.clientWidth; oh = orbit.clientHeight; orbit.width = ow * DPR; orbit.height = oh * DPR; }
    speed += ((hot ? 520 : 190) - speed) * .05; pos += speed * dt;
    o.setTransform(DPR, 0, 0, DPR, 0, 0); o.clearRect(0, 0, ow, oh); o.globalCompositeOperation = 'lighter'; o.lineCap = 'round';
    const L = point(0)[2];
    for (const phase of [0, .5]) {
      const head = pos + phase * L;
      for (let k = 40; k > 0; k--) {
        const a = point(head - k * 3), b = point(head - (k - 1) * 3), q = 1 - k / 40;
        o.strokeStyle = `rgb(182 255 59 / ${q * q})`; o.lineWidth = .5 + q * 2.2; o.beginPath(); o.moveTo(a[0], a[1]); o.lineTo(b[0], b[1]); o.stroke();
      }
      const [x, y] = point(head), g2 = o.createRadialGradient(x, y, 0, x, y, 14);
      g2.addColorStop(0, '#fff'); g2.addColorStop(.18, 'rgb(182 255 59 / .9)'); g2.addColorStop(1, 'transparent');
      o.fillStyle = g2; o.beginPath(); o.arc(x, y, 14, 0, TAU); o.fill();
      if (rnd() < (hot ? .9 : .25)) embers.push({ x, y, vx: (rnd() - .5) * 30, vy: (rnd() - .5) * 30, life: 1 });
    }
    embers = embers.filter((p) => p.life > 0);
    for (const p of embers) { p.x += p.vx * dt; p.y += p.vy * dt; p.life -= dt * 1.1; o.fillStyle = `rgb(182 255 59 / ${Math.max(0, p.life)})`; o.fillRect(p.x, p.y, 1.8, 1.8); }
  };
  requestAnimationFrame(step);
  btn.addEventListener('pointerenter', () => { hot = true; });
  btn.addEventListener('pointerleave', () => { hot = false; btn.style.transform = ''; });
  btn.addEventListener('pointermove', (e) => { const b = btn.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top; btn.style.setProperty('--mx', x + 'px'); btn.style.setProperty('--my', y + 'px'); btn.style.transform = `translate(${(x - b.width / 2) * .06}px, ${(y - b.height / 2) * .2}px)`; });
});
})();
