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

S(0, (L) => {
  const shots = ["signing", "un", "books"].map((n) => art(L, n));
  return {
    shots,
    count: put(el("div", "strip count", shots[2]), 960, 110),
    stamp: put(el("div", "stamp", shots[2], "Since 1946"), 1640, 130, -8),
  };
}, (s, t, g) => {
  const cuts = [g.a - 0.4, T(0, "publishes"), T(0, "There"), end(0)];
  s.shots.forEach((w, k) => drawArt(w, t, cuts[k], cuts[k + 1]));
  counter(s.count, t, T(0, "3,224"), 3224, "volumes");
  rise(s.stamp, t, T(0, "1946"));
});

S(1, (L) => {
  const row = put(el("div", "paras", L), 1080, 700);
  const paras = ["1", "2", "3", "4"].map((n) => el("div", n === "4" ? "para ghost" : "para", row, `paragraph ${n}`));
  return {
    d: doc(L, "26712-en", 960, 320, 1500, -1, "USSR and Malaysia, 1987 · English text"),
    label: put(el("div", "strip", L, "Article 21"), 330, 700, -2),
    row, paras, rg: ring(paras[3]),
  };
}, (s, t, g) => {
  drawDoc(s.d, t, g.a, T(1, "subject"), T(1, "21"));
  const w = T(1, "works");
  rise(s.label, t, w);
  rise(s.row, t, w, 20);
  s.paras.forEach((p, k) => { p.style.opacity = k < 3 ? ease(span(t, w + k * 0.2, w + 0.4 + k * 0.2)) : ease(span(t, T(1, "has"), T(1, "has") + 0.4)); });
  drawRing(s.rg, t, T(1, "exist"));
});

S(2, (L) => {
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
  const a = T(2, "first"), b = T(2, "second");
  rise(s.title, t, g.a);
  rise(s.left, t, a);
  rise(s.right, t, b);
  s.has.forEach((c, i) => { c.style.opacity = ease(span(t, a + i * 0.04, a + 0.3 + i * 0.04)); });
  s.cites.forEach((c, i) => { c.style.opacity = ease(span(t, b + i * 0.12, b + 0.3 + i * 0.12)); });
  drawRing(s.rg, t, T(2, "flags"));
});

S(3, (L) => {
  const f = el("div", "shot funnel", L);
  return {
    f,
    rows: [[8171, "treaties checked"], [37342, "references"]].map(([n, label]) => {
      const row = el("div", "row", f);
      return { row, num: el("div", "num", row), lab: el("div", "lab", row, label), n };
    }),
  };
}, (s, t, g) => {
  shot(s.f, t, g.a - 0.4, end(3));
  const at = [T(3, "8,171"), T(3, "37,342")];
  s.rows.forEach((r, k) => {
    r.row.style.opacity = ease(span(t, at[k], at[k] + 0.4));
    r.num.textContent = Math.round(r.n * ease(span(t, at[k], at[k] + 1))).toLocaleString("en-US");
  });
});
