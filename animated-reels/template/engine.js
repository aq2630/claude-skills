// animated-reels engine: every frame is a pure function of time t (seconds).
// Preview: open reel.html in a browser. Render: scripts/render.py calls __seek(t) per frame.
(() => {
  const R = window.REEL || {};
  const W = 1080, H = 1920, TR = R.transition ?? 0.35;
  const RENDER = new URLSearchParams(location.search).has('render');
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ease = {
    out: p => 1 - Math.pow(1 - p, 3),
    inout: p => (p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
    back: p => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
  };
  document.body.dataset.theme = R.theme || 'purple';

  // ---------- scenes and animated items ----------
  const SEL = '[data-in],[data-count],[data-draw],[data-loop],[data-out]';
  const scenes = [...document.querySelectorAll('.scene')].map((el, i) => ({
    el, i, start: +el.dataset.start, end: +el.dataset.end, tr: el.dataset.tr || 'fade',
    items: [...el.querySelectorAll(SEL)],
  }));
  scenes.forEach(s => s.items.forEach(el => {
    if (el.dataset.in === 'type' && el.dataset.text == null) el.dataset.text = el.textContent;
    if (el.dataset.in === 'draw') el.querySelectorAll('path,line,polyline,polygon,circle,rect,ellipse')
      .forEach(p => { p.setAttribute('pathLength', '1'); p.style.strokeDasharray = '1'; });
  }));

  function item(el, lt) {
    const at = +(el.dataset.at || 0), dur = +(el.dataset.dur || (el.dataset.in === 'type' ? 1 : 0.5));
    const kind = el.dataset.in, raw = (lt - at) / dur, p = clamp(raw), e = ease.out(p);
    let op = 1, tx = 0, ty = 0, sc = 1, rot = 0, blur = 0, clip = null;
    if (kind) {
      if (raw < 0) op = 0;
      else switch (kind) {
        case 'fade': op = e; break;
        case 'rise': op = e; ty = (1 - e) * 70; break;
        case 'drop': op = e; ty = -(1 - e) * 70; break;
        case 'left': op = e; tx = -(1 - e) * 140; break;
        case 'right': op = e; tx = (1 - e) * 140; break;
        case 'pop': op = clamp(p * 3); sc = 0.5 + 0.5 * ease.back(p); break;
        case 'zoom': op = e; sc = 1.3 - 0.3 * e; break;
        case 'blur': op = e; blur = (1 - e) * 24; break;
        case 'wipe': clip = `inset(0 ${(1 - e) * 100}% 0 0)`; break;
        case 'type': { const s = el.dataset.text; el.textContent = s.slice(0, Math.round(s.length * p)); break; }
        case 'draw': el.querySelectorAll('[pathLength]').forEach(q => q.style.strokeDashoffset = 1 - ease.inout(p)); break;
      }
    }
    if (el.dataset.out != null) { const o = clamp((lt - +el.dataset.out) / 0.3); op *= 1 - o; sc *= 1 - 0.08 * o; }
    const loop = el.dataset.loop, lp = lt + at;
    if (loop === 'float') ty += Math.sin(lp * 2.2) * 9;
    if (loop === 'pulse') sc *= 1 + 0.045 * Math.sin(lp * 5);
    if (loop === 'spin') rot += lt * (+el.dataset.speed || 40);
    if (loop === 'drift') { tx += Math.sin(lp * 0.7) * 14; ty += Math.cos(lp * 0.9) * 10; }
    if (loop === 'shake') tx += Math.sin(lp * 40) * 4 * clamp(1 - (lt - at) / 0.4);
    if (el.dataset.count != null) {
      const from = +(el.dataset.from || 0), to = +el.dataset.count, d = +(el.dataset.decimals || 0);
      const v = from + (to - from) * ease.out(clamp((lt - at) / +(el.dataset.cdur || 1.2)));
      el.textContent = (el.dataset.prefix || '') + v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }) + (el.dataset.suffix || '');
    }
    if (el.dataset.draw) {
      const fn = (R.draw || {})[el.dataset.draw];
      if (fn) fn(el.getContext('2d'), Math.max(0, lt - at), el.width, el.height);
    }
    if (!kind && el.dataset.out == null && !loop) return;
    el.style.opacity = op;
    el.style.transform = `translate(${tx}px,${ty}px) scale(${sc}) rotate(${rot}deg)`;
    el.style.filter = blur ? `blur(${blur}px)` : '';
    if (kind === 'wipe') el.style.clipPath = clip;
  }

  function scene(s, t) {
    const lt = t - s.start, last = s.i === scenes.length - 1;
    const on = t >= s.start && (last ? t <= s.end + 5 : t < s.end + TR);
    s.el.style.display = on ? '' : 'none';
    if (!on) return;
    s.el.style.zIndex = 10 + s.i;
    const p = s.i === 0 ? 1 : ease.out(clamp(lt / TR));
    let tf = '';
    if (s.tr === 'slide') tf = `translateX(${(1 - p) * W * 0.35}px)`;
    if (s.tr === 'up') tf = `translateY(${(1 - p) * H * 0.2}px)`;
    if (s.tr === 'zoom') tf = `scale(${1.12 - 0.12 * p})`;
    s.el.style.opacity = s.tr === 'cut' ? 1 : p;
    s.el.style.transform = tf;
    s.items.forEach(el => item(el, lt));
  }

  // ---------- background ----------
  const bg = document.getElementById('bg');
  function background(t) {
    if (!bg) return;
    const b = bg.children;
    if (b[0]) b[0].style.transform = `translate(${Math.sin(t * .23) * 160}px,${Math.cos(t * .19) * 220}px)`;
    if (b[1]) b[1].style.transform = `translate(${Math.cos(t * .17) * 180}px,${Math.sin(t * .21) * 160}px)`;
  }

  // ---------- word captions (from words.js) ----------
  const capEl = document.getElementById('captions');
  const groups = [];
  if (window.WORDS && capEl && R.captions !== false) {
    let g = [];
    const max = R.wordsPerLine || 3;
    WORDS.forEach((w, i) => {
      const prev = WORDS[i - 1];
      if (g.length && (g.length >= max || /[.,!?:;]$/.test(prev.w) || w.s - prev.e > 0.6)) { groups.push(g); g = []; }
      g.push(w);
    });
    if (g.length) groups.push(g);
    if (R.captionsY) capEl.style.top = R.captionsY + 'px';
  }
  let shown = -1;
  function captions(t) {
    if (!groups.length) return;
    let gi = -1;
    for (let i = 0; i < groups.length; i++) {
      const g = groups[i], next = groups[i + 1];
      const until = next ? Math.min(next[0].s, g[g.length - 1].e + 0.7) : g[g.length - 1].e + 0.8;
      if (t >= g[0].s - 0.05 && t < until) { gi = i; break; }
    }
    if (gi !== shown) {
      capEl.innerHTML = gi < 0 ? '' : groups[gi].map(w => `<span>${w.w.replace(/[<>&]/g, '')}</span>`).join(' ');
      shown = gi;
    }
    if (gi < 0) return;
    const g = groups[gi], spans = capEl.children;
    g.forEach((w, i) => spans[i].classList.toggle('on', t >= w.s && (i === g.length - 1 || t < g[i + 1].s)));
    const p = clamp((t - g[0].s + 0.05) / 0.15);
    capEl.style.transform = `translateX(-50%) scale(${0.85 + 0.15 * ease.back(p)})`;
    capEl.style.opacity = clamp(p * 2);
  }

  // ---------- public API used by render.py ----------
  window.__duration = () => R.duration || Math.max(...scenes.map(s => s.end));
  window.__seek = t => { background(t); scenes.forEach(s => scene(s, t)); captions(t); };
  window.__events = () => {
    const ev = [];
    scenes.forEach(s => {
      if (s.el.dataset.sfx) ev.push({ t: s.start, sfx: s.el.dataset.sfx });
      s.el.querySelectorAll('[data-sfx]').forEach(el =>
        ev.push({ t: s.start + +(el.dataset.sfxAt ?? el.dataset.at ?? 0), sfx: el.dataset.sfx, dur: +(el.dataset.dur || 1) }));
    });
    return ev;
  };

  // ---------- preview mode ----------
  const stage = document.getElementById('stage');
  if (RENDER) {
    document.body.classList.add('render');
    __seek(0);
    document.fonts.ready.then(() => { window.__ready = true; });
    return;
  }
  const fit = () => { const k = Math.min(innerWidth / W, (innerHeight - 70) / H); stage.style.transform = `scale(${k})`; stage.parentElement.style.width = W * k + 'px'; stage.parentElement.style.height = H * k + 'px'; };
  addEventListener('resize', fit); fit();
  const audio = R.audio ? new Audio(R.audio) : null;
  const bar = document.createElement('div'); bar.id = 'controls';
  bar.innerHTML = '<button id="pp">Play</button><input id="scrub" type="range" min="0" step="0.01"><span id="tt">0.0s</span>';
  document.body.appendChild(bar);
  const pp = bar.querySelector('#pp'), scrub = bar.querySelector('#scrub'), tt = bar.querySelector('#tt');
  scrub.max = __duration();
  let playing = false, t0 = 0, clock = 0;
  const now = () => audio ? audio.currentTime : clock + (playing ? (performance.now() - t0) / 1000 : 0);
  const toggle = () => {
    playing = !playing; pp.textContent = playing ? 'Pause' : 'Play';
    if (audio) playing ? audio.play() : audio.pause();
    else if (playing) t0 = performance.now(); else clock = now();
  };
  pp.onclick = toggle;
  addEventListener('keydown', e => { if (e.code === 'Space') { e.preventDefault(); toggle(); } });
  scrub.oninput = () => { const v = +scrub.value; if (audio) audio.currentTime = v; clock = v; t0 = performance.now(); __seek(v); tt.textContent = v.toFixed(1) + 's'; };
  (function loop() {
    let t = now();
    if (t > __duration()) { t = 0; if (audio) audio.currentTime = 0; clock = 0; t0 = performance.now(); }
    if (playing) { __seek(t); scrub.value = t; tt.textContent = t.toFixed(1) + 's'; }
    requestAnimationFrame(loop);
  })();
  __seek(0);
})();
