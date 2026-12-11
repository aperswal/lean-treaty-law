timeline();

function art(parent, name) {
  const wrap = el("div", "shot", parent);
  el("img", "full", wrap).src = `../art/${name}.jpg`;
  return wrap;
}
function drawArt(wrap, t, a, b) {
  shot(wrap, t, a, b);
  wrap.firstChild.style.transform = `scale(${1.02 + 0.06 * span(t, a, b + 2)})`;
}
function counter(node, t, a, n, label) {
  rise(node, t, a);
  node.textContent = `${Math.round(n * ease(span(t, a, a + 1))).toLocaleString("en-US")} ${label}`;
}
const end = (i) => (i + 1 < SEG.length ? SEG[i + 1].a - 0.4 : window.DURATION + 1);

function cam(parent, name) {
  const wrap = el("div", "shot", parent);
  const c = el("div", "cam", wrap);
  el("img", "full", c).src = `../art/${name}.jpg`;
  return { wrap, c };
}
function pen(parent, d, x, y, w, h) {
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 100 30");
  svg.classList.add("sig");
  Object.assign(svg.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px` });
  const path = document.createElementNS(NS, "path");
  path.setAttribute("d", d);
  path.setAttribute("pathLength", "1");
  svg.appendChild(path);
  parent.appendChild(svg);
  return path;
}
function ink(path, t, a, dur = 0.9) {
  const k = ease(span(t, a, a + dur));
  path.style.strokeDashoffset = 1 - k;
  path.parentNode.style.opacity = k > 0 ? 1 : 0;
}
const LANGS = [["Fran\u00e7ais", 290, 250, -4], ["Espa\u00f1ol", 1640, 240, 3], ["\u0420\u0443\u0441\u0441\u043a\u0438\u0439", 240, 440, 2], ["Deutsch", 1700, 400, -3], ["\u4e2d\u6587", 300, 630, -2], ["Dansk", 1700, 560, 4]];
S(R(2), (L) => {
  const one = cam(L, "signing"), two = cam(L, "un");
  return {
    one, two,
    sigs: [pen(one.c, "M2 22 C10 2 16 28 24 12 S34 4 38 20 S52 26 58 10 S70 18 78 14 L96 12", 760, 640, 300, 90),
           pen(one.c, "M4 18 C12 4 18 26 28 14 C34 6 40 24 50 16 S66 6 72 20 S88 22 96 8", 1010, 700, 290, 86)],
    reg: put(el("div", "stamp", one.c, "Registered with the UN"), 1300, 790, -9),
    anyone: strip(one.wrap, "Anyone can read it", 1560, 170, 2),
    vols: [0, 1, 2, 3, 4].map((k) => put(el("div", "spine", two.wrap, `<b>UNTS</b><span>${k + 1}</span>`), 1450 + k * 78, 800, 0)),
    title: strip(two.wrap, "United Nations Treaty Series", 960, 140, -1.5, "strip count"),
    langs: LANGS.map(([x, cx, cy, r]) => strip(two.wrap, x, cx, cy, r)),
    trans: [strip(two.wrap, "English", 560, 800, -2, "strip lang"), strip(two.wrap, "French", 880, 800, 2, "strip lang")],
    made: put(el("div", "stamp", two.wrap, "UN translation"), 1210, 800, -7),
    books: art(L, "books"),
    count: null, stamp: null, sweep: null,
  };
}, (s, t, g) => {
  const cuts = [g.a - 0.4, T(R(2), "publishes"), T(R(2), "There"), end(R(2))];
  shot(s.one.wrap, t, cuts[0], cuts[1]);
  const p1 = ease(span(t, cuts[0], cuts[1]));
  s.one.c.style.transform = `scale(${1 + 0.2 * p1}) translate(${-2 * p1}%, ${-4 * p1}%)`;
  s.sigs.forEach((path, k) => ink(path, t, T(R(2), "sign") + k * 0.45));
  const r = T(R(2), "register"), kr = spring(span(t, r, r + 0.3));
  s.reg.style.opacity = clamp(kr * 3);
  s.reg.style.transform = `translate(-50%, -50%) rotate(-9deg) scale(${1.7 - 0.7 * kr})`;
  rise(s.anyone, t, T(R(2), "anyone"));
  shot(s.two.wrap, t, cuts[1], cuts[2]);
  const p2 = span(t, cuts[1], cuts[2]);
  s.two.c.style.transform = `scale(${1.08 + 0.1 * p2}) translateX(${3 - 6 * ease(p2)}%)`;
  const pub = T(R(2), "publishes");
  s.vols.forEach((v, k) => {
    const a = pub + 0.2 + k * 0.22, kv = ease(span(t, a, a + 0.35));
    v.style.opacity = kv;
    v.style.transform = `translate(-50%, -50%) translateY(${(1 - kv) * -500}px) rotate(${(1 - kv) * 20}deg)`;
  });
  const c = T(R(2), "called"), kc = spring(span(t, c, c + 0.35));
  s.title.style.opacity = clamp(kc * 3);
  s.title.style.transform = `translate(-50%, -50%) rotate(-1.5deg) scale(${1.4 - 0.4 * kc})`;
  const lg = T(R(2), "languages");
  s.langs.forEach((n, k) => rise(n, t, lg - 0.2 + k * 0.16, 80));
  const fade = 1 - 0.6 * ease(span(t, T(R(2), "plus"), T(R(2), "plus") + 0.4));
  s.langs.forEach((n) => { n.style.opacity *= fade; });
  rise(s.trans[0], t, T(R(2), "English"), 60);
  rise(s.trans[1], t, T(R(2), "French"), 60);
  const m = T(R(2), "made"), km = spring(span(t, m, m + 0.3));
  s.made.style.opacity = clamp(km * 3);
  s.made.style.transform = `translate(-50%, -50%) rotate(-7deg) scale(${1.7 - 0.7 * km})`;
  drawArt(s.books, t, cuts[2], cuts[3]);
  if (!s.count) {
    s.count = put(el("div", "strip count", s.books), 960, 110);
    s.stamp = put(el("div", "stamp", s.books, "Since 1946"), 1640, 130, -8);
    s.sweep = el("div", "sweep", s.books);
  }
  counter(s.count, t, T(R(2), "3,224"), 3224, "volumes");
  rise(s.stamp, t, T(R(2), "1946"));
  const sw = ease(span(t, T(R(2), "all"), T(R(2), "all") + 1.1));
  s.sweep.style.opacity = sw > 0 && sw < 1 ? 1 : 0;
  s.sweep.style.left = `${-200 + sw * 2320}px`;
});

S(R(3), (L) => {
  const row = put(el("div", "paras", L), 1080, 700);
  const paras = ["1", "2", "3", "4"].map((n) => el("div", n === "4" ? "para ghost" : "para", row, `paragraph ${n}`));
  return {
    d: doc(L, "26712-en", 960, 320, 1500, -1, "USSR and Malaysia, 1987 · English text"),
    label: put(el("div", "strip", L, "Article 21"), 330, 700, -2),
    row, paras, rg: ring(paras[3]),
  };
}, (s, t, g) => {
  drawDoc(s.d, t, g.a, T(R(3), "subject"), T(R(3), "21"));
  const w = T(R(3), "works");
  rise(s.label, t, w);
  rise(s.row, t, w, 20);
  s.paras.forEach((p, k) => { p.style.opacity = k < 3 ? ease(span(t, w + k * 0.2, w + 0.4 + k * 0.2)) : ease(span(t, T(R(3), "has"), T(R(3), "has") + 0.4)); });
  drawRing(s.rg, t, T(R(3), "exist"));
});

S(R(5), (L) => {
  const left = put(el("div", "index", L, "<h4>Articles it has</h4>"), 560, 500, -1);
  const right = put(el("div", "index", L, "<h4>Articles it points to</h4>"), 1380, 500, 1);
  const lc = el("div", "chips", left), rc = el("div", "chips", right);
  const cites = [29, 7, 14, 16, 15, 10, 18, 4, 31, 12].map((n) => el("div", n === 31 ? "chip bad" : "chip", rc, String(n)));
  return {
    left, right, cites,
    has: Array.from({ length: 30 }, (_, i) => el("div", "chip", lc, String(i + 1))),
    title: strip(L, "France and Nigeria, tax treaty, 1990", 960, 130),
    rg: ring(cites[8]),
  };
}, (s, t, g) => {
  const a = T(R(5), "first"), b = T(R(5), "second");
  rise(s.title, t, g.a);
  rise(s.left, t, a);
  rise(s.right, t, b);
  s.has.forEach((c, i) => { c.style.opacity = ease(span(t, a + i * 0.04, a + 0.3 + i * 0.04)); });
  s.cites.forEach((c, i) => { c.style.opacity = ease(span(t, b + i * 0.12, b + 0.3 + i * 0.12)); });
  drawRing(s.rg, t, T(R(5), "flags"));
});

S(R(6), (L) => {
  const f = el("div", "shot funnel", L);
  return {
    f,
    rows: [[8171, "treaties checked"], [37342, "references"]].map(([n, label]) => {
      const row = el("div", "row", f);
      return { row, num: el("div", "num", row), lab: el("div", "lab", row, label), n };
    }),
  };
}, (s, t, g) => {
  shot(s.f, t, g.a - 0.4, end(R(6)));
  const at = [T(R(6), "8,171"), T(R(6), "37,342")];
  s.rows.forEach((r, k) => {
    r.row.style.opacity = ease(span(t, at[k], at[k] + 0.4));
    r.num.textContent = Math.round(r.n * ease(span(t, at[k], at[k] + 1))).toLocaleString("en-US");
  });
});
