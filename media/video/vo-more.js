function stamped(parent, text, x, y, rot, cls = "stamp") {
  return put(el("div", cls, parent, text), x, y, rot);
}
function slam(node, t, a) {
  const k = spring(span(t, a, a + 0.35));
  node.style.opacity = clamp(k * 3);
  node.style.transform = `translate(-50%, -50%) rotate(${node.dataset.rot || 0}deg) scale(${1.6 - 0.6 * k})`;
}

S(R(4), (L) => ({
  laws: [["US laws", 420], ["Canadian laws", 960], ["Indian laws", 1500]].map(([name, x], k) => ({
    card: strip(L, name, x, 380, k % 2 ? 1.5 : -1.5),
    ok: stamped(L, "Checked", x + 90, 470, -8, "stamp ok"),
  })),
  treaties: strip(L, "UN treaties", 960, 740, -1, "strip count"),
  q: stamped(L, "?", 1210, 700, 10),
}), (s, t, g) => {
  const at = [T(R(4), "US"), T(R(4), "Canadian"), T(R(4), "Indian")];
  const dim = 1 - 0.55 * ease(span(t, T(R(4), "treaties"), T(R(4), "treaties") + 0.5));
  s.laws.forEach((l, k) => {
    rise(l.card, t, at[k] - 0.1);
    slam(l.ok, t, at[k] + 0.45);
    l.card.style.opacity *= dim;
    l.ok.style.opacity *= dim;
  });
  rise(s.treaties, t, T(R(4), "treaties") - 0.2);
  slam(s.q, t, T(R(4), "too"));
});

const EIGHT = ["26712-en", "28607-en", "4161-en", "38005-en", "21317-en", "38415-en", "36304-en", "40316-en"];
S(R(7), (L) => {
  const [a, b] = [0, 1].map(() => el("div", "shot", L));
  const num = put(el("div", "num big", a), 960, 470);
  return {
    a, b, num,
    of: put(el("div", "strip", a, "of 37,342 references"), 960, 260, -1),
    lab: put(el("div", "strip", a, "point to text that doesn't exist"), 960, 720, 1),
    head: put(el("div", "strip", b, "Checked against the other languages"), 960, 120, -1),
    docs: EIGHT.map((name, k) => { const d = doc(b, name, 270 + (k % 4) * 460, 380 + Math.floor(k / 4) * 330, 420, k % 2 ? 1.2 : -1.2); d.node.classList.add("thumb"); return d; }),
    stamps: EIGHT.map((_, k) => stamped(b, "Real mistake", 320 + (k % 4) * 460, 470 + Math.floor(k / 4) * 330, -9)),
  };
}, (s, t, g) => {
  const cut = [g.a - 0.4, T(R(7), "opened"), end(R(7))];
  shot(s.a, t, cut[0], cut[1]);
  rise(s.of, t, g.a - 0.2);
  rise(s.num, t, T(R(7), "Eight"));
  s.num.textContent = String(Math.max(1, Math.round(8 * ease(span(t, T(R(7), "Eight"), T(R(7), "Eight") + 0.6)))));
  rise(s.lab, t, T(R(7), "point"));
  shot(s.b, t, cut[1], cut[2]);
  const two = T(R(7), "two");
  s.docs.forEach((d, k) => {
    drawDoc(d, t, cut[1] + k * 0.12, T(R(7), "compared") + k * 0.08, k === 1 || k === 2 ? two : null);
    if (k !== 1 && k !== 2) d.node.style.opacity *= 1 - 0.75 * ease(span(t, two, two + 0.4));
  });
  rise(s.head, t, T(R(7), "compared"));
  s.stamps.forEach((st, k) => {
    slam(st, t, T(R(7), "real") + k * 0.1);
    if (k !== 1 && k !== 2) st.style.opacity *= 1 - 0.75 * ease(span(t, two, two + 0.4));
  });
});

S(R(10), (L) => ({
  en: doc(L, "36304-en", 500, 430, 820, -1, "One treaty · English text"),
  fr: doc(L, "36304-fr", 1420, 430, 820, 1, "Same treaty · French text"),
  bind: [stamped(L, "Legally binding", 560, 640, -7), stamped(L, "Legally binding", 1480, 640, 6)],
  vs: put(el("div", "vs", L, "="), 960, 440),
  q: strip(L, "Do the numbers match?", 960, 820, -1),
}), (s, t, g) => {
  rise(s.vs, t, T(R(10), "compared"));
  const n = T(R(10), "numbers");
  drawDoc(s.en, t, T(R(10), "two") - 0.2, n);
  drawDoc(s.fr, t, T(R(10), "languages") - 0.1, n + 0.2);
  s.bind.forEach((b, k) => slam(b, t, T(R(10), "binding") - 0.3 + k * 0.25));
  s.vs.textContent = t > T(R(10), "match") ? "?" : "=";
  rise(s.q, t, n);
});

S(R(12), (L) => {
  const bg = art(L, "books");
  return {
    bg,
    more: stamped(bg, "More to find", 1500, 200, -7),
    url: strip(bg, "github.com/aperswal/lean-treaty-law", 960, 470, -1, "strip url"),
    below: strip(bg, "Link below ↓", 960, 600, 1),
    who: [strip(bg, "Lawyers", 640, 790, -2, "strip count"), strip(bg, "Translators", 1280, 790, 2, "strip count")],
    help: stamped(bg, "Help check the rest", 960, 930, -4),
  };
}, (s, t, g) => {
  drawArt(s.bg, t, g.a - 0.4, end(R(12)));
  slam(s.more, t, T(R(12), "more"));
  rise(s.url, t, T(R(12), "code"));
  rise(s.below, t, T(R(12), "link"));
  rise(s.who[0], t, T(R(12), "lawyer"));
  rise(s.who[1], t, T(R(12), "translator"));
  slam(s.help, t, T(R(12), "help"));
});

window.ready = Promise.all([...document.images].map((img) => img.complete ? Promise.resolve() : new Promise((r) => { img.onload = r; img.onerror = r; })));
window.seek(0);
