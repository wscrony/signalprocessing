const $ = (i) => document.getElementById(i),
  TAU = 2 * Math.PI,
  cos = Math.cos,
  sin = Math.sin,
  PI = Math.PI,
  calm = matchMedia("(prefers-reduced-motion:reduce)").matches;
/* 신호 = c + Σ a cos(2πft+p). 변환은 닫힌 식으로 정확히 계산 */
const val = (s, t) => s.p.reduce((v, q) => v + q.a * cos(TAU * q.f * t + (q.p || 0)), s.c || 0);
const E = (u, T) => {
  const z = PI * u * T,
    m = Math.abs(z) < 1e-9 ? T : (T * sin(z)) / z;
  return [m * cos(z), -m * sin(z)];
};
const FT = (s, f, T) => {
  const o = E(f, T);
  let r = (s.c || 0) * o[0],
    i = (s.c || 0) * o[1];
  for (const q of s.p) {
    const c = (cos(q.p || 0) * q.a) / 2,
      d = (sin(q.p || 0) * q.a) / 2,
      A = E(f - q.f, T),
      B = E(f + q.f, T);
    r += c * A[0] - d * A[1] + c * B[0] + d * B[1];
    i += c * A[1] + d * A[0] + c * B[1] - d * B[0];
  }
  return [r, i];
};
const pick = (z, m) => (m == "re" ? z[0] : m == "im" ? z[1] : Math.hypot(...z));
const amp = (s) => (s.c || 0) + s.p.reduce((v, q) => v + q.a, 0);
/* 캔버스 틀 */
const figs = [],
  KEYS = ["bg", "ink", "mut", "line", "red", "blue", "mix", "rot", "sun", "sunt", "tint"];
const colors = (el) => {
  const p = document.createElement("span");
  p.hidden = true;
  el.parentNode.appendChild(p);
  const k = {};
  for (const n of KEYS) {
    p.style.color = `var(--${n})`;
    k[n] = getComputedStyle(p).color;
  }
  p.remove();
  return k;
};
const fig = (id, draw) => {
  const c = typeof id == "string" ? $(id) : id,
    o = { c, draw, vis: false, dirty: true, k: null };
  figs.push(o);
  ro.observe(c);
  io.observe(c);
  return o;
};
const ro = new ResizeObserver((es) =>
  es.forEach((e) => {
    const o = figs.find((o) => o.c == e.target);
    if (o) {
      o.dirty = true;
      wake();
    }
  })
);
const io = new IntersectionObserver(
  (es) =>
    es.forEach((e) => {
      const o = figs.find((o) => o.c == e.target);
      if (o) {
        o.vis = e.isIntersecting;
        wake();
      }
    }),
  { rootMargin: "120px" }
);
const redo = (...a) =>
    a.forEach((o) => {
      o.dirty = true;
      wake();
    }),
  all = () =>
    figs.forEach((o) => {
      o.k = null;
      o.dirty = true;
      wake();
    });
const mo = new MutationObserver(all);
mo.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
matchMedia("(prefers-color-scheme:dark)").addEventListener("change", all);
document.fonts?.ready.then(all);
let readExperiment = () => ({});
let updatePython = () => {};
const players = [];
let queued = false;
function wake() {
  if (queued) return;
  queued = true;
  requestAnimationFrame((ts) => {
    queued = false;
    loop(ts);
  });
}
document.addEventListener("click", wake);
document.addEventListener("input", wake);

const player = (btn, o, step, start, stop) => {
  const b = $(btn),
    name = b.textContent,
    p = {
      on: false,
      o,
      step,
      play(v) {
        if (v && !p.on) start?.();
        p.on = v;
        b.textContent = v ? "멈추기" : name;
        if (!v) stop?.();
      },
    };
  b.onclick = () => p.play(!p.on);
  players.push(p);
  return p;
};
let last = 0;
const loop = (ts) => {
  const dt = Math.min(0.05, (ts - last) / 1000 || 0);
  last = ts;
  for (const p of players) if (p.on && p.o.vis) p.step(dt);
  for (const o of figs)
    if (o.vis && o.dirty) {
      const w = o.c.clientWidth,
        h = o.c.clientHeight,
        d = Math.min(2, devicePixelRatio || 1);
      if (!w || !h) continue;
      o.dirty = false;
      if (o.c.width != Math.round(w * d) || o.c.height != Math.round(h * d)) {
        o.c.width = Math.round(w * d);
        o.c.height = Math.round(h * d);
      }
      o.k ??= colors(o.c);
      const g = o.c.getContext("2d");
      g.setTransform(d, 0, 0, d, 0, 0);
      g.clearRect(0, 0, w, h);
      g.lineJoin = g.lineCap = "round";
      g.font = '13px "IBM Plex Sans KR","Noto Sans KR","Noto Sans CJK KR",sans-serif';
      o.draw(g, w, h, o.k);
    }
  updatePython();
  if (players.some((p) => p.on && p.o.vis)) wake();
};
const range = (id, fmt, fn) => {
  const e = $(id),
    o = $(id + "-o"),
    r = {
      get v() {
        return +e.value;
      },
      set(v) {
        e.value = v;
        up();
      },
      e,
    },
    up = () => {
      o.textContent = fmt(+e.value);
      fn && fn();
    };
  o.textContent = fmt(+e.value);
  e.addEventListener("input", () => {
    r.user?.();
    up();
  });
  return r;
};
const seg = (id, fn) => {
  const b = [...$(id).children];
  b.forEach(
    (x) =>
      (x.onclick = () => {
        b.forEach((y) => y.setAttribute("aria-pressed", y == x));
        fn(x.dataset.v);
      })
  );
};
const hz = (v) => v.toFixed(2) + " Hz",
  n2 = (v) => {
    const s = v.toFixed(2);
    return (s == "-0.00" ? "0.00" : s).replace("-", "−");
  };

/* 그리기 도구 */
const text = (g, s, x, y, c, a = "left", b = "alphabetic") => {
  g.fillStyle = c;
  g.textAlign = a;
  g.textBaseline = b;
  g.fillText(s, x, y);
};
const seg2 = (g, x, y, X, Y, c, w = 1, d = []) => {
  g.strokeStyle = c;
  g.lineWidth = w;
  g.setLineDash(d);
  g.beginPath();
  g.moveTo(x, y);
  g.lineTo(X, Y);
  g.stroke();
  g.setLineDash([]);
};
const curve = (g, n, fn, c, w = 2, d = []) => {
  g.strokeStyle = c;
  g.lineWidth = w;
  g.setLineDash(d);
  g.beginPath();
  for (let i = 0; i <= n; i++) {
    const p = fn(i / n);
    i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]);
  }
  g.stroke();
  g.setLineDash([]);
};
const dot = (g, x, y, r, c, s, w = 2.5) => {
  g.beginPath();
  g.arc(x, y, r, 0, TAU);
  g.fillStyle = c;
  g.fill();
  if (s) {
    g.strokeStyle = s;
    g.lineWidth = w;
    g.stroke();
  }
};
const arrow = (g, x, y, X, Y, c, w = 3) => {
  const a = Math.atan2(Y - y, X - x),
    L = Math.hypot(X - x, Y - y),
    h = Math.min(11, L * 0.5);
  if (L < 1) return;
  seg2(g, x, y, X - h * 0.6 * cos(a), Y - h * 0.6 * sin(a), c, w);
  g.fillStyle = c;
  g.beginPath();
  g.moveTo(X, Y);
  g.lineTo(X - h * cos(a - 0.42), Y - h * sin(a - 0.42));
  g.lineTo(X - h * cos(a + 0.42), Y - h * sin(a + 0.42));
  g.fill();
};
const axes = (
  g,
  w,
  h,
  k,
  {
    x: [x0, x1],
    y: [y0, y1],
    xt = [],
    yt = [],
    title = "",
    fx = String,
    fy = String,
    xn = "",
    top = 30,
    bot = 26,
    l = 36,
    r = 14,
  }
) => {
  const X = (v) => l + ((v - x0) / (x1 - x0)) * (w - l - r),
    Y = (v) => h - bot - ((v - y0) / (y1 - y0)) * (h - top - bot);
  for (const v of yt) {
    seg2(g, l, Y(v), w - r, Y(v), v == 0 ? k.mut : k.line, v == 0 ? 1.3 : 1);
    text(g, fy(v), l - 7, Y(v), k.mut, "right", "middle");
  }
  if (!yt.includes(0) && y0 <= 0 && y1 >= 0) seg2(g, l, Y(0), w - r, Y(0), k.mut, 1.3);
  xt.forEach(
    (v, i) =>
      (i == xt.length - 2 && xn && X(xt[i + 1]) - X(v) < 34) ||
      text(
        g,
        fx(v) + (i == xt.length - 1 ? xn : ""),
        Math.min(X(v), w - r),
        h - 6,
        k.mut,
        i == xt.length - 1 ? "right" : "center"
      )
  );
  text(g, title, l, 15, k.ink);
  return { X, Y, l, r, top, bot };
};
const plane = (g, w, h, k, R, lim, title) => {
  const cx = w / 2,
    cy = h / 2 + (title ? 8 : 0),
    S = R / lim;
  seg2(g, cx - R - 8, cy, cx + R + 8, cy, k.line, 1.3);
  seg2(g, cx, cy - R - 6, cx, cy + R + 6, k.line, 1.3);
  g.strokeStyle = k.line;
  g.lineWidth = 1;
  g.beginPath();
  g.arc(cx, cy, S, 0, TAU);
  g.stroke();
  if (title) text(g, title, 6, 15, k.ink);
  return { P: (z) => [cx + S * z[0], cy - S * z[1]], S, cx, cy };
};
const wpt = (s, f, t) => {
  const v = val(s, t),
    a = TAU * f * t;
  return [v * cos(a), -v * sin(a)];
};
const wind = (g, m, s, f, T, c, w = 1.8) => {
  const mf = Math.max(f, ...s.p.map((q) => q.f)),
    n = Math.ceil(Math.max(60, T * mf * 96));
  curve(g, n, (u) => m.P(wpt(s, f, u * T)), c, w);
};
const com = (g, m, k, z, r = 8) => {
  const p = m.P(z);
  seg2(g, m.cx, m.cy, p[0], p[1], k.ink, 3);
  dot(g, p[0], p[1], r, k.sun, k.ink);
};
const ints = (a, b, s = 1) => {
  const o = [];
  for (let v = a; v <= b + 1e-9; v += s) o.push(+v.toFixed(4));
  return o;
};
const drag = (c, fn) => {
  let on = 0;
  const mv = (e) => {
    const r = c.getBoundingClientRect();
    fn(e.clientX - r.left);
  };
  c.addEventListener("pointerdown", (e) => {
    on = 1;
    c.setPointerCapture(e.pointerId);
    mv(e);
  });
  c.addEventListener("pointermove", (e) => on && mv(e));
  for (const t of ["pointerup", "pointercancel"]) c.addEventListener(t, () => (on = 0));
};
const fr = (v) => {
  const n = Math.round(v * 12);
  if (Math.abs(v * 12 - n) > 0.02) return v.toFixed(2);
  const g = (a, b) => (b ? g(b, a % b) : a),
    q = g(n, 12) || 12;
  return n % 12 ? `${n / q}/${12 / q}` : String(n / 12);
};
const clockPlane = (g, cx, cy, R, H, k) => {
  for (const q of [1, 2]) {
    g.strokeStyle = k.line;
    g.lineWidth = 1.1;
    g.beginPath();
    g.arc(cx, cy, q * H, 0, TAU);
    g.stroke();
  }
  seg2(g, cx - R, cy, cx + R, cy, k.line, 1.2);
  seg2(g, cx, cy - R, cx, cy + R, k.line, 1.2);
  text(g, "0°", cx + R + 5, cy, k.mut, "left", "middle");
  text(g, "90°", cx, cy + R + 15, k.mut, "center");
  text(g, "180°", cx - R - 5, cy, k.mut, "right", "middle");
  text(g, "270°", cx, cy - R - 7, k.mut, "center");
};
