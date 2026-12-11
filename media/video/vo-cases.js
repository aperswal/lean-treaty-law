function mapShot(parent, name, origin, labels, stampText, at = [470, 770]) {
  const w = art(parent, name);
  w.firstChild.style.transformOrigin = origin;
  return { w, labels: labels.map(([x, cx, cy, r]) => strip(w, x, cx, cy, r)), stamp: put(el("div", "stamp", w, stampText), at[0], at[1], -6) };
}
function drawMap(m, t, a, b) {
  drawArt(m.w, t, a, b);
  m.labels.forEach((n, k) => rise(n, t, a + 0.5 + k * 0.4));
  rise(m.stamp, t, a + 0.5 + m.labels.length * 0.4);
}
function dayBar(parent, marks) {
  const bar = el("div", "bar", parent);
  const x = (d) => `${(d / 200) * 100}%`;
  return {
    bar, fill: el("div", "fill", bar),
    marks: marks.map(([d, cls, text, dy]) => {
      const tick = el("div", `tick ${cls}`, bar);
      tick.style.left = x(d);
      const lab = el("div", "barlab", parent, text);
      lab.style.left = `${260 + (d / 200) * 1400}px`;
      lab.style.top = `${dy}px`;
      lab.style.transform = "translateX(-50%)";
      return { tick, lab };
    }),
    who: el("div", "who", bar), x,
  };
}

S(4, (L) => {
  const [b, c, d] = [0, 1, 2].map(() => el("div", "shot", L));
  const row = put(el("div", "boxes", c), 960, 560);
  return {
    map: mapShot(L, "map-fr-ng", "50% 85%", [["France", 1080, 170, -2], ["Nigeria", 1190, 860, 2]], "Tax treaty · 1990"),
    back: mapShot(L, "map-fr-ng", "40% 30%", [["France", 1080, 170, -2]], "Overseas territories"),
    b, c, d, row,
    en: doc(b, "28607-en", 960, 470, 1600, -0.6, "France and Nigeria · Article 28 · English text"),
    fr: doc(d, "28607-fr", 960, 470, 1600, 0.6, "France and Nigeria · Article 28 · French text"),
    title: strip(c, "The treaty has 30 articles", 960, 260, -1.5),
    boxes: Array.from({ length: 31 }, (_, k) => {
      const box = el("div", k === 30 ? "box ghost" : "box", row, String(k + 1));
      box.style.left = `${k * 51}px`;
      return box;
    }),
    arrow: el("div", "arrow", row),
  };
}, (s, t, g) => {
  const cut = [g.a - 0.4, T(4, "Article"), T(4, "But"), T(4, "English"), T(4, "So"), end(4)];
  drawMap(s.map, t, cut[0], cut[1]);
  shot(s.b, t, cut[1], cut[2]);
  drawDoc(s.en, t, cut[1], T(4, "It"), T(4, "31"));
  shot(s.c, t, cut[2], cut[3]);
  rise(s.title, t, cut[2]);
  rise(s.row, t, cut[2], 20);
  const k = ease(span(t, cut[2] + 1.0, cut[2] + 1.8));
  s.boxes.forEach((box, i) => {
    box.style.opacity = i === 30 ? ease(span(t, cut[2] + 1.6, cut[2] + 2.0)) : ease(span(t, cut[2] + i * 0.015, cut[2] + 0.3 + i * 0.015));
    box.style.background = i === 27 && t > cut[2] + 0.8 ? "#ffd23f" : "";
  });
  s.arrow.style.left = `${27 * 51 + 22}px`;
  s.arrow.style.width = `${3 * 51 * k}px`;
  shot(s.d, t, cut[3], cut[4]);
  drawDoc(s.fr, t, cut[3], cut[3] + 0.4, T(4, "French"));
  drawMap(s.back, t, cut[4], cut[5]);
});

S(5, (L) => {
  const [b, c, d] = [0, 1, 2].map(() => el("div", "shot", L));
  return {
    map: mapShot(L, "map-dk-ch", "60% 50%", [["Denmark", 1420, 500, -2], ["Switzerland", 1450, 790, 2]], "Berne · 14 January 1957"),
    b, c, d,
    inc: put(el("div", "pair", b, "<h3>Income treaty</h3><div class='big'>14 articles</div>"), 560, 480, -1),
    inh: put(el("div", "pair", b, "<h3>Inheritance treaty</h3><div class='big'>8 articles</div>"), 1360, 480, 1),
    da: doc(c, "4161-da", 960, 450, 1600, -0.5, "Inheritance treaty · signed Danish text"),
    docs: [
      doc(d, "4160-en", 960, 300, 1250, -0.8, "Income treaty, 14 articles · UN English translation"),
      doc(d, "4161-en", 960, 720, 1250, 0.8, "Inheritance treaty, 8 articles · UN English translation"),
    ],
    copied: strip(d, "Copied from the income treaty", 1500, 525, -3, "strip redline"),
  };
}, (s, t, g) => {
  const cut = [g.a - 0.4, T(5, "One"), T(5, "inheritance", 1), T(5, "But"), end(5)];
  drawMap(s.map, t, cut[0], cut[1]);
  shot(s.b, t, cut[1], cut[2]);
  rise(s.inc, t, T(5, "income"), 50);
  rise(s.inh, t, T(5, "inheritance"), 50);
  shot(s.c, t, cut[2], cut[3]);
  drawDoc(s.da, t, cut[2], T(5, "ending"), T(5, "8", 1));
  shot(s.d, t, cut[3], cut[4]);
  s.docs.forEach((d, k) => drawDoc(d, t, cut[3] + k * 0.3, cut[3] + 0.5, T(5, "14", 1) + k * 0.3));
  rise(s.copied, t, T(5, "copied"));
});

S(6, (L) => {
  const [a, c, d, e] = [0, 1, 2, 3].map(() => el("div", "shot", L));
  return {
    a, c, d, e,
    rule: strip(a, "Days worked abroad in a year", 960, 330, -1),
    ruleBar: dayBar(a, [[120, "", "Under the limit, only your home country taxes your pay", 700]]),
    map: mapShot(L, "map-ve-cz", "30% 50%", [["Venezuela", 420, 700, -2], ["Czech Republic", 1250, 300, 2]], "Tax treaty · English and Spanish", [1300, 780]),
    en: doc(c, "39779-en", 960, 470, 1600, -0.6, "Venezuela and Czech Republic · English text"),
    es: doc(d, "39779-es", 960, 470, 1600, 0.6, "Venezuela and Czech Republic · Spanish text"),
    title: strip(e, "Days a Czech engineer works in Venezuela", 960, 200, -1),
    bar: dayBar(e, [[153, "", "English limit, 153", 330], [183, "red", "Spanish limit, 183", 700]]),
    taxed: strip(e, "Taxed in Venezuela under the English version", 960, 790, 0, "strip"),
    free: strip(e, "Not taxed there under the Spanish version", 960, 885, 0, "strip redline"),
  };
}, (s, t, g) => {
  const cut = [g.a - 0.4, T(6, "Venezuela"), T(6, "English", 1), T(6, "Spanish", 1), T(6, "So"), end(6)];
  shot(s.a, t, cut[0], cut[1]);
  rise(s.rule, t, cut[0] + 0.4);
  s.ruleBar.fill.style.width = s.ruleBar.x(120 * ease(span(t, T(6, "If"), T(6, "If") + 1.5)));
  s.ruleBar.marks.forEach((m) => { m.tick.style.opacity = ease(span(t, T(6, "If"), T(6, "If") + 0.4)); m.lab.style.opacity = ease(span(t, T(6, "home"), T(6, "home") + 0.4)); });
  s.ruleBar.who.style.opacity = 0;
  drawMap(s.map, t, cut[1], cut[2]);
  shot(s.c, t, cut[2], cut[3]);
  drawDoc(s.en, t, cut[2], cut[2] + 0.4, T(6, "153"));
  shot(s.d, t, cut[3], cut[4]);
  drawDoc(s.es, t, cut[3], cut[3] + 0.4, T(6, "183"));
  shot(s.e, t, cut[4], cut[5]);
  rise(s.title, t, cut[4]);
  s.bar.marks.forEach((m, k) => { const a = cut[4] + 0.3 + k * 0.4; m.tick.style.opacity = ease(span(t, a, a + 0.4)); m.lab.style.opacity = ease(span(t, a, a + 0.4)); });
  const w = T(6, "engineer");
  s.bar.fill.style.width = s.bar.x(170 * ease(span(t, w, w + 1.6)));
  s.bar.who.style.left = s.bar.x(170 * ease(span(t, w, w + 1.6)));
  s.bar.who.style.opacity = ease(span(t, w, w + 0.3));
  rise(s.taxed, t, T(6, "owes"));
  rise(s.free, t, T(6, "none"));
});

window.ready = Promise.all([...document.images].map((img) => img.complete ? Promise.resolve() : new Promise((r) => { img.onload = r; img.onerror = r; })));
window.seek(0);
