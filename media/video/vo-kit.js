const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => 1 - Math.pow(1 - clamp(x), 3);
const spring = (x) => { const c = clamp(x); return 1 - Math.pow(1 - c, 3) * Math.cos(c * Math.PI * 0.5); };
const span = (t, a, b) => clamp((t - a) / (b - a));
const stage = document.getElementById("stage");
const META = window.FIGURES || {};
const NS = "http://www.w3.org/2000/svg";
const scenes = [];
let SEG = [];

function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let x = Math.imul(s ^ (s >>> 15), 1 | s);
    x ^= x + Math.imul(x ^ (x >>> 7), 61 | x);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}
function timeline() {
  SEG = window.VO.lines.map((line) => {
    const words = [];
    const pieces = line.pieces.map((p) => {
      const ws = p.text.split(/\s+/);
      const piece = { a: p.a, b: p.b, from: words.length, to: words.length + ws.length };
      words.push(...ws);
      return piece;
    });
    return { a: line.a, b: line.b, row: line.row, words, pieces };
  });
  window.SEGMENTS = SEG.map((s) => ({ a: s.a, b: s.b, row: s.row }));
  window.DURATION = window.VO.duration;
}
const R = (row) => SEG.findIndex((s) => s.row === row);
function at(seg, idx) {
  const p = seg.pieces.find((x) => idx < x.to);
  return p.a + ((idx - p.from) / (p.to - p.from)) * (p.b - p.a);
}
function T(i, word, n = 0) {
  const bare = SEG[i].words.map((w) => w.replace(/^[^\w]+|[^\w]+$/g, ""));
  let seen = -1;
  const idx = bare.findIndex((w) => w === word && ++seen === n);
  if (idx < 0) throw new Error(`word ${word} #${n} not in line ${i}`);
  return at(SEG[i], idx);
}
function el(tag, cls, parent, html) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (html !== undefined) node.innerHTML = html;
  (parent || stage).appendChild(node);
  return node;
}
function put(node, x, y, rot = 0) {
  node.style.left = `${x}px`;
  node.style.top = `${y}px`;
  node.dataset.rot = rot;
  node.style.opacity = 0;
  return node;
}
function rise(node, t, a, dist = 40, scale = 1) {
  const k = spring(span(t, a, a + 0.6));
  node.style.opacity = k;
  node.style.transform = `translate(-50%, -50%) translateY(${(1 - k) * dist}px) rotate(${node.dataset.rot || 0}deg) scale(${scale})`;
}
function strip(parent, text, x, y, rot = 0, cls = "strip") {
  return put(el("div", cls, parent, text), x, y, rot);
}
function ring(parent) {
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 100 100");
  svg.setAttribute("preserveAspectRatio", "none");
  svg.classList.add("ring");
  const path = document.createElementNS(NS, "path");
  let d = "";
  for (let k = 0; k <= 72; k++) {
    const u = k / 72, th = -Math.PI * 0.7 + u * Math.PI * 2.2;
    const j = 1 + 0.035 * Math.sin(3 * th + 1.3) + 0.07 * u;
    d += `${k ? "L" : "M"}${(50 + 49 * j * Math.cos(th)).toFixed(2)} ${(50 + 47 * j * Math.sin(th)).toFixed(2)}`;
  }
  path.setAttribute("d", d);
  path.setAttribute("pathLength", "1");
  path.setAttribute("vector-effect", "non-scaling-stroke");
  svg.appendChild(path);
  parent.appendChild(svg);
  return { svg, path };
}
function drawRing(rg, t, a) {
  const k = a === null ? 0 : ease(span(t, a, a + 0.55));
  rg.path.style.strokeDasharray = k > 0.995 ? "none" : "1 1";
  rg.path.style.strokeDashoffset = 1 - k;
  rg.svg.style.opacity = k > 0.01 ? 1 : 0;
}
function doc(parent, name, x, y, w, rot = 0, label) {
  const node = put(el("div", "doc", parent), x, y, rot);
  node.style.width = `${w}px`;
  if (label) el("div", "doclabel", node, label);
  el("div", "tape", node);
  const pg = el("div", "pg", node);
  const img = el("img", "", pg);
  img.src = `../figures/${name}-plain.png`;
  const boxes = (META[name] || { boxes: [] }).boxes;
  return { node, img, boxes, hls: boxes.map(() => el("div", "hl", pg)), rg: ring(pg) };
}
function drawDoc(d, t, a, hlAt, ringAt = null) {
  const nw = d.img.naturalWidth || 1080, nh = d.img.naturalHeight || 258;
  rise(d.node, t, a, 50, 1 + 0.03 * span(t, a, a + 10));
  const pct = (v, n) => `${(v / n) * 100}%`;
  d.boxes.forEach((box, i) => {
    const h = d.hls[i];
    h.style.left = pct(box[0], nw);
    h.style.top = pct(box[1], nh);
    h.style.width = pct(box[2] - box[0], nw);
    h.style.height = pct(box[3] - box[1], nh);
    h.style.transform = `scaleX(${ease(span(t, hlAt + i * 0.35, hlAt + 0.5 + i * 0.35))})`;
  });
  const bx = d.boxes.length ? [d.boxes[0]] : [[0, 0, 0, 0]];
  const x0 = Math.min(...bx.map((b) => b[0])), y0 = Math.min(...bx.map((b) => b[1]));
  const x1 = Math.max(...bx.map((b) => b[2])), y1 = Math.max(...bx.map((b) => b[3]));
  const px = 30 + 0.06 * (x1 - x0), py = 16 + 0.45 * (y1 - y0);
  const s = d.rg.svg.style;
  s.left = pct(x0 - px, nw);
  s.top = pct(y0 - py, nh);
  s.width = pct(x1 - x0 + 2 * px, nw);
  s.height = pct(y1 - y0 + 2 * py, nh);
  drawRing(d.rg, t, ringAt);
}
function shot(node, t, a, b) {
  const on = t >= a && t <= b;
  node.style.display = on ? "block" : "none";
  node.style.opacity = Math.min(ease(span(t, a, a + 0.3)), 1 - ease(span(t, b - 0.3, b)));
}
function S(i, build, draw) {
  const layer = el("div", "layer");
  scenes.push({ i, layer, st: build(layer), draw });
  scenes.sort((x, y) => x.i - y.i);
}
function chunks(words) {
  const out = [];
  let cur = [];
  words.forEach((w, i) => {
    cur.push(i);
    if (cur.length >= 4 || (/[,.:;?!"]$/.test(w) && cur.length >= 2)) { out.push(cur); cur = []; }
  });
  if (cur.length) out.push(cur);
  return out.map((ix) => ({ from: ix[0], to: ix[ix.length - 1] + 1 }));
}
const cap = el("div", "", document.body);
cap.id = "cap";
let capKey = "";
function caption(t) {
  const seg = SEG.find((x) => t >= x.a && t < x.b + 0.4);
  const p = seg && seg.pieces.find((x, k) => t < x.b + 0.3 || k === seg.pieces.length - 1);
  if (!p || t < p.a - 0.05) { cap.style.opacity = 0; return; }
  const words = seg.words.slice(p.from, p.to);
  const list = chunks(words);
  const when = (x) => p.a + (x / words.length) * (p.b - p.a);
  const c = list.find((x, k) => t < when(x.to) || k === list.length - 1);
  const start = when(c.from), key = `${seg.a}:${p.from + c.from}`;
  if (key !== capKey) {
    capKey = key;
    cap.innerHTML = words.slice(c.from, c.to).map((w) => `<span class="${/\d/.test(w) ? "y" : ""}">${w}</span>`).join(" ");
  }
  const k = spring(span(t, start, start + 0.16));
  cap.style.opacity = 1;
  cap.style.transform = `scale(${0.92 + 0.08 * k})`;
}
const grain = el("canvas", "", document.body);
grain.id = "grain";
grain.width = 480; grain.height = 270;
const gctx = grain.getContext("2d");
const gimg = gctx.createImageData(480, 270);
function drawGrain(t) {
  const r = rng(Math.floor(t * 12) + 11);
  for (let p = 0; p < gimg.data.length; p += 4) {
    const v = 205 + r() * 50;
    gimg.data[p] = v; gimg.data[p + 1] = v; gimg.data[p + 2] = v * 0.97; gimg.data[p + 3] = 255;
  }
  gctx.putImageData(gimg, 0, 0);
}
window.seek = async (t) => {
  scenes.forEach((s, n) => {
    const a = SEG[s.i].a - 0.4, b = n + 1 < scenes.length ? SEG[scenes[n + 1].i].a - 0.4 : window.DURATION + 1;
    const on = t >= a && t <= b;
    s.layer.style.display = on ? "block" : "none";
    if (!on) return;
    s.layer.style.opacity = Math.min(ease(span(t, a, a + 0.35)), 1 - ease(span(t, b - 0.35, b)));
    s.layer.style.transform = `scale(${1 + 0.02 * span(t, a, b)})`;
    s.draw(s.st, t, SEG[s.i]);
  });
  caption(t);
  drawGrain(t);
};
