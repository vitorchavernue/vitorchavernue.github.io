// The same 592 squares (about 100 rows each) drawn in three states: raw, cleaned, delivered.
// Pointing at one square follows that block of rows through the three layers.
(() => {
  const PARTS = [464, 77, 51];               // transactions, accounts, customers
  const REJECTS = { 58: 0, 131: 0, 212: 0, 347: 0, 290: 1, 405: 2, 502: 3 }; // square -> reason
  const COLORS = { bronze: '#74442a', silver: '#d2d7dc', gold: '#f4b71e', ink: '#14171c', stop: '#c8201a' };
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const noise = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

  const squares = [];
  PARTS.forEach((count, part) => {
    for (let n = 0; n < count; n++) squares.push({ i: squares.length, part, reason: REJECTS[squares.length] });
  });

  document.querySelectorAll('.flow').forEach(flow => {
    const canvas = flow.querySelector('canvas');
    const ctx = canvas.getContext('2d');
    const read = document.getElementById(canvas.dataset.read);
    const words = JSON.parse(canvas.dataset.words);
    let W = 0, H = 0, tall = false, size = 8, fields = [], picked = null, started = 0, raf = 0;

    function layout() {
      W = canvas.clientWidth; H = canvas.clientHeight;
      if (!W || !H) return false;
      const dpr = Math.min(devicePixelRatio || 1, 2);
      canvas.width = W * dpr; canvas.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      tall = W <= 760;
      const pad = tall ? 18 : Math.max(16, Math.min(32, W * .022)), head = tall ? 92 : 122;
      fields = [0, 1, 2].map(k => tall
        ? { x: 0, y: k * H / 3, w: W, h: H / 3 }
        : { x: k * W / 3, y: 0, w: W / 3, h: H });
      const area = fields.map(f => ({ x: f.x + pad, y: f.y + head, w: f.w - 2 * pad, h: f.h - head - pad }));

      // delivered: three bars built from the squares
      const gap = 18; let best = { p: 0, k: 1 };
      for (let k = 4; k < 40; k++) {
        const p = Math.min((area[2].w - 2 * gap) / (3 * k), (area[2].h - 24) / Math.ceil(458 / k));
        if (p > best.p) best = { p, k };
      }
      const { p, k } = best;
      size = Math.max(3, p - 1.6);
      const barsLeft = area[2].x, base = area[2].y + area[2].h - 24;
      layout.names = PARTS.map((_, part) => ({ x: barsLeft + part * (k * p + gap), y: base + 18, text: words.parts[part] }));
      const filled = [0, 0, 0];

      // cleaned: an even grid, with a tray for the rejected ones
      const tray = size * 1.5 + 22, g = area[1];
      let cols = 1; while (Math.ceil(592 / cols) * (g.w / cols) > g.h - tray) cols++;
      const step = g.w / cols;
      let out = 0;
      squares.forEach(s => {
        const a = area[0], m = size;
        s.p0 = { x: a.x + m + noise(s.i, 1) * (a.w - 2 * m), y: a.y + m + noise(s.i, 2) * (a.h - 2 * m), r: noise(s.i, 3) * 3, s: size * (.55 + noise(s.i, 4) * .95) };
        const cell = { x: g.x + (s.i % cols + .5) * step, y: g.y + (Math.floor(s.i / cols) + .5) * step };
        s.hole = cell;
        if (s.reason === undefined) {
          s.p1 = { ...cell, r: 0, s: size };
          const n = filled[s.part]++;
          s.p2 = { x: barsLeft + s.part * (k * p + gap) + (n % k + .5) * p, y: base - (Math.floor(n / k) + .5) * p, r: 0, s: size };
        } else {
          s.p1 = { x: g.x + size + out++ * (size + 10), y: g.y + g.h - size, r: 0, s: size * 1.25 };
          s.p2 = null;
        }
      });
      return true;
    }

    function box(p, color) {
      ctx.fillStyle = color;
      if (!p.r) { ctx.fillRect(p.x - p.s / 2, p.y - p.s / 2, p.s, p.s); return; }
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.r); ctx.fillRect(-p.s / 2, -p.s / 2, p.s, p.s); ctx.restore();
    }
    const ease = t => t < 0 ? 0 : t > 1 ? 1 : 1 - (1 - t) ** 3;
    const mix = (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, r: a.r * (1 - t), s: a.s + (b.s - a.s) * t });

    function draw(now) {
      raf = 0;
      const t = still ? 9 : (now - started) / 1000;
      [COLORS.bronze, COLORS.silver, COLORS.gold].forEach((c, k) => {
        const f = fields[k]; ctx.fillStyle = c; ctx.fillRect(Math.floor(f.x), Math.floor(f.y), Math.ceil(f.w) + 1, Math.ceil(f.h) + 1);
      });
      const dim = picked ? .34 : 1;
      ctx.globalAlpha = dim;
      squares.forEach(s => box(s.p0, `rgba(255,255,255,${.5 + noise(s.i, 5) * .45})`));
      squares.forEach(s => {
        const a = ease((t - .25 - noise(s.i, 6) * .7) / .8);
        if (a <= 0) return;
        const bad = s.reason !== undefined;
        if (bad) {
          ctx.strokeStyle = COLORS.stop; ctx.lineWidth = 1.5;
          if (a === 1) ctx.strokeRect(s.hole.x - size / 2, s.hole.y - size / 2, size, size);
        }
        box(mix(s.p0, s.p1, a), bad ? COLORS.stop : COLORS.ink);
      });
      squares.forEach(s => {
        if (!s.p2) return;
        const a = ease((t - 1.25 - noise(s.i, 7) * .7) / .8);
        if (a > 0) box(mix(s.p1, s.p2, a), COLORS.ink);
      });
      ctx.globalAlpha = 1;
      if (t > 1.9) {
        ctx.fillStyle = COLORS.ink; ctx.font = '600 14px Archivo, sans-serif'; ctx.textBaseline = 'alphabetic';
        layout.names.forEach(n => ctx.fillText(n.text, n.x, n.y));
      }
      if (picked) trace(picked);
      if (t < 2.9 && !still) raf = requestAnimationFrame(draw);
    }

    function trace(s) {
      const stops = s.p2 ? [s.p0, s.p1, s.p2] : [s.p0, s.p1];
      const color = s.p2 ? COLORS.ink : COLORS.stop;
      ctx.lineCap = 'round';
      [[7, '#fff'], [3, color]].forEach(([w, c]) => {
        ctx.beginPath(); ctx.lineWidth = w; ctx.strokeStyle = c;
        stops.forEach((p, k) => {
          if (!k) return ctx.moveTo(p.x, p.y);
          const q = stops[k - 1];
          if (tall) ctx.bezierCurveTo(q.x, (q.y + p.y) / 2, p.x, (q.y + p.y) / 2, p.x, p.y);
          else ctx.bezierCurveTo((q.x + p.x) / 2, q.y, (q.x + p.x) / 2, p.y, p.x, p.y);
        });
        ctx.stroke();
      });
      stops.forEach(p => { box({ ...p, r: 0, s: size + 12 }, '#fff'); box({ ...p, r: 0, s: size + 5 }, color); });
    }

    const paint = () => { if (!raf && fields.length) raf = requestAnimationFrame(draw); };
    function pick(s) {
      if (s === picked) return;
      picked = s;
      read.textContent = !s ? words.idle : s.p2 ? words.good[s.part] : words.bad[s.reason];
      paint();
    }
    function nearest(e) {
      const r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      let hit = null, d = 26 ** 2;
      squares.forEach(s => [s.p0, s.p1, s.p2].forEach(p => {
        if (!p) return;
        const q = (p.x - x) ** 2 + (p.y - y) ** 2;
        if (q < d) { d = q; hit = s; }
      }));
      return hit;
    }
    canvas.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') pick(nearest(e)); });
    canvas.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') pick(null); });
    canvas.addEventListener('click', e => pick(nearest(e)));
    const good = squares.filter(s => s.reason === undefined), bad = squares.filter(s => s.reason !== undefined);
    let turn = 0;
    const next = (list, stride) => { let s; do s = list[(turn++ * stride + 7) % list.length]; while (s === picked); pick(s); };
    document.getElementById(canvas.dataset.good).addEventListener('click', () => next(good, 173));
    document.getElementById(canvas.dataset.bad).addEventListener('click', () => next(bad, 3));

    const resize = new ResizeObserver(() => { if (layout()) { if (!started) started = performance.now(); paint(); } });
    resize.observe(canvas);
    document.fonts?.ready.then(paint);
  });
})();

// Concepts page: filters the terms while the person types, ignoring accents.
(() => {
  const plain = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  document.querySelectorAll('.find input').forEach(input => {
    const main = input.closest('main'), none = main.querySelector('.none');
    input.addEventListener('input', () => {
      const q = plain(input.value.trim());
      let any = false;
      main.querySelectorAll('.terms').forEach(group => {
        let left = 0;
        group.querySelectorAll('article').forEach(a => { a.hidden = !plain(a.textContent).includes(q); if (!a.hidden) left++; });
        group.hidden = !left; if (left) any = true;
      });
      none.hidden = any;
    });
  });
})();
