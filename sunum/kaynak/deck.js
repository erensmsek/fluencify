// Fluencify · project presentation (EN) · 30 min, 6 speakers
// Design: Figma "Fluencify design language" (Tinte #2F3FD1, Papier #FBF9F4, Textmarker #E4F35A,
// Graphit #1B1D24, skill colours, Bricolage Grotesque + Geist, "Die Stimme" mark, wave motif).
const path = require("path");
const pptxgen = require("pptxgenjs");

const OUT = process.argv[2] || path.join(__dirname, "Fluencify-Presentation.pptx");
const SHOTS = process.argv[3]; // folder with Figma screen PNGs
const A = (f) => path.join(__dirname, "assets", f);

const THEME = {
  name: "Fluencify",
  headFontFace: "Bricolage Grotesque",
  bodyFontFace: "Geist",
  colors: {
    dk1: "1B1D24", // Graphit
    lt1: "FFFFFF",
    dk2: "161E57", // Tinte 900 (navy)
    lt2: "FBF9F4", // Papier
    accent1: "2F3FD1", // Tinte 600
    accent2: "E4F35A", // Textmarker
    accent3: "0B7C7E", // Lesen
    accent4: "7A4FD8", // Hören
    accent5: "A35F00", // Schreiben
    accent6: "C2306F", // Sprechen
    hlink: "2F3FD1",
    folHlink: "2532A8",
  },
};

// palette (hex) — brand tokens from the Figma file
const K = {
  tinte: "2F3FD1", tinte50: "EEF1FF", tinte100: "DDE3FF", tinte200: "BAC6FF", tinte300: "8E9FFB",
  tinte400: "6577F2", tinte700: "2532A8", tinte800: "1E2A80", navy: "161E57",
  papier: "FBF9F4", papier100: "F5F1E8", marker: "E4F35A", white: "FFFFFF",
  graphit: "1B1D24", g700: "3C404C", g500: "6B7080", g300: "A9ADB8", g100: "E6E7EB",
  lesen: "0B7C7E", hoeren: "7A4FD8", schreiben: "A35F00", sprechen: "C2306F", korrektur: "D93636",
};
const HEAD = "Bricolage Grotesque";
const BODY = "Geist";
const W = 13.333, H = 7.5, MX = 0.7, CW = W - 2 * MX;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = "Fluencify – Project Presentation";
pres.author = "Fluencify team";
pres.company = "Türkisch-Deutsche Universität";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

// ---------------- layouts ----------------
pres.defineSlideMaster({
  title: "DARK",
  background: { path: A("bg-tinte.png") },
  objects: [],
});
pres.defineSlideMaster({
  title: "LIGHT",
  background: { color: K.papier },
  objects: [
    { text: { text: "fluencify", options: { x: MX, y: 6.92, w: 2, h: 0.36, fontFace: HEAD, fontSize: 15, bold: true, color: K.tinte, margin: 0, valign: "middle" } } },
    { placeholder: { options: { name: "overline", type: "body", x: MX, y: 0.5, w: 8.2, h: 0.3, fontFace: BODY, fontSize: 12, bold: true, color: K.tinte, charSpacing: 2, margin: 0, valign: "middle" }, text: "" } },
    { placeholder: { options: { name: "speaker", type: "body", x: 8.6, y: 0.5, w: CW + MX - 8.6, h: 0.3, fontFace: BODY, fontSize: 12, color: K.g500, align: "right", margin: 0, valign: "middle" }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.82, w: CW, h: 0.9, fontFace: HEAD, fontSize: 32, bold: true, color: K.graphit, margin: 0, valign: "top", align: "left" }, text: "" } },
  ],
  slideNumber: { x: W - MX - 0.6, y: 6.92, w: 0.6, h: 0.36, fontFace: BODY, fontSize: 11, color: K.g500, align: "right" },
});
pres.defineSlideMaster({
  title: "DEMO",
  background: { path: A("bg-navy.png") },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 1.15, w: 5.9, h: 1.5, fontFace: HEAD, fontSize: 34, bold: true, color: K.white, margin: 0, valign: "top", align: "left" }, text: "" } },
    { placeholder: { options: { name: "speaker", type: "body", x: MX, y: 6.92, w: 5, h: 0.36, fontFace: BODY, fontSize: 12, color: K.tinte200, margin: 0, valign: "middle" }, text: "" } },
  ],
  slideNumber: { x: W - MX - 0.6, y: 6.92, w: 0.6, h: 0.36, fontFace: BODY, fontSize: 11, color: K.tinte200, align: "right" },
});

// ---------------- helpers ----------------
function tb(slide, text, o) {
  slide.addText(text, Object.assign({ isTextBox: true, margin: 0, fontFace: BODY, color: K.graphit, valign: "top" }, o));
}
function card(slide, x, y, w, h, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: o.r ?? 0.14,
    fill: { color: o.fill ?? K.white },
    line: o.line === null ? { type: "none" } : { color: o.line ?? K.g100, width: 0.75 },
    objectName: o.name,
  });
}
function iconCircle(slide, x, y, d, color, icon) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color }, line: { type: "none" } });
  const p = d * 0.25;
  slide.addImage({ path: A(`ic-${icon}.png`), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p });
}
function chip(slide, text, x, y, w, o = {}) {
  const h = o.h ?? 0.34;
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: h / 2, fill: { color: o.fill ?? K.marker }, line: { type: "none" } });
  tb(slide, text, { x, y, w, h, fontSize: o.size ?? 11, bold: true, color: o.color ?? K.navy, align: "center", valign: "middle", charSpacing: o.cs ?? 1 });
}
function header(slide, overline, title, speaker) {
  slide.addText(overline, { placeholder: "overline" });
  slide.addText(title, { placeholder: "title" });
  if (speaker) slide.addText(speaker, { placeholder: "speaker" });
}
function bullets(items, o = {}) {
  return items.map((t, i) => ({
    text: t,
    options: { bullet: { indent: 16 }, breakLine: i < items.length - 1, paraSpaceAfter: o.gap ?? 8 },
  }));
}

// demo slide: steps on the right, account + "watch for" on the left
function demoSlide({ section, title, minutes, speaker, account, steps, watch, notes }) {
  const s = pres.addSlide({ masterName: "DEMO", sectionTitle: section });
  chip(s, `LIVE DEMO · ${minutes}`, MX, 0.62, 2.05);
  s.addText(title, { placeholder: "title" });
  s.addText(speaker, { placeholder: "speaker" });
  // account
  card(s, MX, 3.0, 5.9, 1.05, { fill: K.tinte800, line: null });
  iconCircle(s, MX + 0.25, 3.22, 0.6, K.marker, "user");
  tb(s, "ACCOUNT", { x: MX + 1.05, y: 3.2, w: 4.6, h: 0.25, fontSize: 11, bold: true, color: K.marker, charSpacing: 2 });
  tb(s, account, { x: MX + 1.05, y: 3.47, w: 4.7, h: 0.4, fontSize: 15, color: K.white });
  // watch for
  card(s, MX, 4.3, 5.9, 2.25, { fill: K.tinte800, line: null });
  iconCircle(s, MX + 0.25, 4.52, 0.6, K.marker, "eye");
  tb(s, "WATCH FOR", { x: MX + 1.05, y: 4.5, w: 4.6, h: 0.25, fontSize: 11, bold: true, color: K.marker, charSpacing: 2 });
  tb(s, watch, { x: MX + 1.05, y: 4.8, w: 4.6, h: 1.6, fontSize: 16, color: K.white });
  // steps
  const x0 = 7.15, sw = W - MX - x0;
  const sh = 1.36, gap = 0.14;
  const total = steps.length * sh + (steps.length - 1) * gap;
  let y = Math.max(0.62, (6.6 - total) / 2 + 0.3);
  steps.forEach(([act, detail], i) => {
    card(s, x0, y, sw, sh, { fill: K.white, line: null, r: 0.12 });
    s.addShape(pres.shapes.OVAL, { x: x0 + 0.25, y: y + 0.28, w: 0.5, h: 0.5, fill: { color: K.tinte }, line: { type: "none" } });
    tb(s, String(i + 1), { x: x0 + 0.25, y: y + 0.28, w: 0.5, h: 0.5, fontFace: HEAD, fontSize: 18, bold: true, color: K.white, align: "center", valign: "middle" });
    tb(s, act, { x: x0 + 0.98, y: y + 0.2, w: sw - 1.2, h: 0.5, fontSize: 16, bold: true, color: K.graphit, valign: "middle" });
    tb(s, detail, { x: x0 + 0.98, y: y + 0.7, w: sw - 1.2, h: 0.55, fontSize: 14, color: K.g700 });
    y += sh + gap;
  });
  s.addNotes(notes);
  return s;
}


// ---------------- extra helpers (v2) ----------------
function line(slide, x1, y1, x2, y2, o = {}) {
  const opts = {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    line: { color: o.color ?? K.g500, width: o.width ?? 1.25, dashType: o.dash ? "dash" : "solid" },
  };
  if (o.end) opts.line.endArrowType = o.end;
  if (o.begin) opts.line.beginArrowType = o.begin;
  if (x2 < x1) opts.flipH = true;
  if (y2 < y1) opts.flipV = true;
  slide.addShape(pres.shapes.LINE, opts);
}
function label(slide, text, x, y, w, o = {}) {
  tb(slide, text, Object.assign({ x, y, w, h: o.h ?? 0.24, fontSize: o.size ?? 10, color: o.color ?? K.g700, align: o.align ?? "left", valign: "middle" }, o.extra || {}));
}
const ST = {
  done: { text: "umgesetzt", fill: K.lesen },
  part: { text: "teilweise", fill: K.schreiben },
  none: { text: "nicht umgesetzt", fill: K.korrektur },
  pass: { text: "Pass", fill: K.lesen },
  yes: { text: "Yes", fill: K.korrektur },
  partly: { text: "Partly", fill: K.schreiben },
};
function stCell(key, size) {
  const s0 = ST[key];
  return { text: s0.text, options: { bold: true, color: K.white, fill: { color: s0.fill }, align: "center", fontSize: size } };
}
function table(slide, header, rows, o) {
  const hdr = header.map((t) => ({ text: t, options: { bold: true, color: K.white, fill: { color: K.navy }, fontSize: o.hsize ?? o.size ?? 11 } }));
  const body = rows.map((r, ri) =>
    r.map((c) => {
      const cell = c && typeof c === "object" && "text" in c ? c : { text: String(c) };
      return { text: cell.text, options: Object.assign({ fill: { color: ri % 2 ? K.papier100 : K.white } }, cell.options || {}) };
    })
  );
  slide.addTable([hdr, ...body], {
    x: o.x, y: o.y, w: o.w, colW: o.colW, rowH: o.rowH,
    fontFace: BODY, fontSize: o.size ?? 11, color: K.graphit, valign: "middle",
    border: { type: "solid", pt: 0.5, color: K.g100 }, margin: [0.04, 0.08, 0.04, 0.08],
    objectName: o.name,
  });
}
// UML class box: returns geometry
function classBox(slide, x, y, w, name, stereo, attrs, ops, o = {}) {
  const lh = 0.175, pad = 0.07;
  const hh = stereo ? 0.48 : 0.34;
  const ah = Math.max(1, attrs.length) * lh + 2 * pad;
  const oh = Math.max(1, ops.length) * lh + 2 * pad;
  const h = hh + ah + oh;
  const fill = o.fill ?? K.white;
  slide.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: o.border ?? K.tinte, width: 1 }, objectName: o.name });
  slide.addShape(pres.shapes.RECTANGLE, { x, y, w, h: hh, fill: { color: o.head ?? K.tinte50 }, line: { color: o.border ?? K.tinte, width: 1 } });
  const runs = [];
  if (stereo) runs.push({ text: `«${stereo}»`, options: { fontSize: 9.5, color: K.g500, breakLine: true } });
  runs.push({ text: name, options: { bold: true, fontSize: 12, color: K.navy, italic: !!o.abstract } });
  tb(slide, runs, { x, y, w, h: hh, align: "center", valign: "middle" });
  line(slide, x, y + hh + ah, x + w, y + hh + ah, { color: o.border ?? K.tinte, width: 1 });
  tb(slide, attrs.length ? attrs.join("\n") : " ", { x: x + 0.08, y: y + hh + pad - 0.02, w: w - 0.14, h: ah - pad, fontSize: 10, color: K.graphit, lineSpacing: 12.6 });
  tb(slide, ops.length ? ops.join("\n") : " ", { x: x + 0.08, y: y + hh + ah + pad - 0.02, w: w - 0.14, h: oh - pad, fontSize: 10, color: K.graphit, lineSpacing: 12.6 });
  return { x, y, w, h, cx: x + w / 2, cy: y + h / 2, r: x + w, b: y + h };
}

// ======================================================================
// 1 · TITLE — Eren
// ======================================================================
const SEC1 = "1 · Idea & motivation (Eren)";
pres.addSection({ title: SEC1 });
let s = pres.addSlide({ masterName: "DARK", sectionTitle: SEC1 });
chip(s, "INF303 · SOFTWARE ENGINEERING · MEILENSTEIN III", MX + 0.05, 0.85, 5.1);
tb(s, "fluencify", { x: MX, y: 1.35, w: 7.2, h: 1.75, fontFace: HEAD, fontSize: 104, bold: true, color: K.white, charSpacing: -2, valign: "middle" });
tb(s, "From zero German to TestDaF-ready,\nwith honest AI feedback.", { x: MX + 0.05, y: 3.2, w: 6.7, h: 1.1, fontFace: HEAD, fontSize: 24, bold: true, color: K.white });
tb(s, "Final presentation · Türkisch-Deutsche Universität · 18.12.2026", { x: MX + 0.05, y: 4.6, w: 6.4, h: 0.4, fontSize: 16, color: K.tinte100 });
tb(s, "Eren Şimşek · Emir Tuna Yar · Mert Oğuz Mirzaoğlu · Muhammed Eren Bağ · Ali Eren Yaşa · Kayra Görgeç · Yiğithan Doğru", { x: MX + 0.05, y: 6.35, w: 11.8, h: 0.4, fontSize: 13, color: K.tinte100 });
s.addImage({ path: A("mark-white.png"), x: 7.55, y: 1.55, w: 5.0, h: 5.0 / 1.5333 });
s.addNotes(
  "SPEAKER: Eren Şimşek · 00:00–00:20\n\n" +
  "Good morning. We are the Fluencify team. Fluencify is a web platform that takes a learner from zero German to being ready for the TestDaF — the exam you need to study at a German university.\n\n" +
  "Our plan for the next 30 minutes follows our project: the idea, how we planned it, how we built it, what we achieved — with live demos — and our conclusion. Six of us will speak."
);

// ======================================================================
// 2 · TEAM — who did what
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC1 });
header(s, "THE TEAM · WHO DID WHAT", "Seven people, seven work streams, one platform", "Eren Şimşek");
const team = [
  ["Eren Şimşek", "Project lead · architecture · backend · exam simulation", "compass", K.tinte, "Speaks 00:00 & 26:30"],
  ["Emir Tuna Yar", "Scrum Master · grammar content · placement test", "grad", K.tinte800, "Speaks 05:00"],
  ["Mert Oğuz Mirzaoğlu", "Vocabulary content · flashcards · daily plan", "layers", K.tinte700, "Speaks 09:30"],
  ["Muhammed Eren Bağ", "AI gateway · Schreiben feedback · calibration", "schreiben", K.schreiben, "Speaks 13:00"],
  ["Ali Eren Yaşa", "Lesen content · paper TestDaF · presentation mode", "lesen", K.lesen, "Speaks 19:00"],
  ["Kayra Görgeç", "Hören & Sprechen content · speaking tests", "audio", K.hoeren, "Speaks 22:30"],
  ["Yiğithan Doğru", "Teacher module · live quiz · demo data · TTS", "school", K.g700, "Presented by Muhammed"],
];
{
  const cw4 = (CW - 3 * 0.3) / 4, ch = 2.25;
  team.forEach(([name, role, icon, color, when], i) => {
    const row = i < 4 ? 0 : 1, col = i < 4 ? i : i - 4;
    const x = MX + col * (cw4 + 0.3), y = 1.95 + row * (ch + 0.25);
    card(s, x, y, cw4, ch, { name: `team-${i}` });
    iconCircle(s, x + 0.25, y + 0.25, 0.58, color, icon);
    tb(s, name, { x: x + 0.25, y: y + 0.95, w: cw4 - 0.4, h: 0.36, fontFace: HEAD, fontSize: 15, bold: true });
    tb(s, role, { x: x + 0.25, y: y + 1.33, w: cw4 - 0.45, h: 0.55, fontSize: 11.5, color: K.g500 });
    tb(s, when, { x: x + 0.25, y: y + 1.92, w: cw4 - 0.45, h: 0.25, fontSize: 11, bold: true, color: K.tinte });
  });
  const x = MX + 3 * (cw4 + 0.3), y = 1.95 + ch + 0.25;
  card(s, x, y, cw4, ch, { fill: K.tinte50, line: null, name: "team-note" });
  tb(s, "Everyone presents what they built.", { x: x + 0.25, y: y + 0.3, w: cw4 - 0.5, h: 0.8, fontFace: HEAD, fontSize: 17, bold: true, color: K.tinte });
  tb(s, "Code team: Eren, Muhammed, Yiğithan. Content team: Emir, Mert, Ali, Kayra — each also built a feature. Points: slide 27.", { x: x + 0.25, y: y + 1.05, w: cw4 - 0.45, h: 1.05, fontSize: 11.5, color: K.g700 });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 00:20–01:20\n\n" +
  "We are seven people. Three of us — Muhammed, Yiğithan and I — mostly built the platform. Emir, Mert, Ali and Kayra wrote all the learning content, and each of them also built one feature. Everyone presents the part they built.\n\n" +
  "Yiğithan built the teacher module and the live quiz. He is ill and can't be here today, so Muhammed will present his part. You will see who did how much on our individual-performance slide at the end."
);

// ======================================================================
// 3 · PROBLEM — Eren
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC1 });
header(s, "THE PROBLEM", "One exam decides who can study in Germany", "Eren Şimşek");
{
  const stats = [
    ["TDN 4", "in all four parts", "is what most German universities ask for: Lesen, Hören, Schreiben and Sprechen.", K.tinte],
    ["2 formats", "digital and paper", "Different timing, navigation and answer rules. Not knowing the format alone costs points.", K.tinte],
    ["Feedback", "is missing", "Writing and speaking are the hardest parts — and feedback on them needs a teacher: slow and expensive.", K.korrektur],
    ["B1", "is where apps stop", "General language apps teach words and grammar, not academic German or TestDaF's task types.", K.tinte],
  ];
  const cw = (CW - 3 * 0.3) / 4;
  stats.forEach(([big, lab, desc, color], i) => {
    const x = MX + i * (cw + 0.3), y = 2.0;
    card(s, x, y, cw, 3.55, { name: `stat-${i}` });
    tb(s, big, { x: x + 0.28, y: y + 0.3, w: cw - 0.5, h: 0.9, fontFace: HEAD, fontSize: 40, bold: true, color, valign: "middle", fit: "shrink" });
    tb(s, lab, { x: x + 0.28, y: y + 1.3, w: cw - 0.5, h: 0.4, fontSize: 15, bold: true });
    tb(s, desc, { x: x + 0.28, y: y + 1.85, w: cw - 0.5, h: 1.6, fontSize: 14, color: K.g700 });
  });
  tb(s, "We know this from our own studies: we are students of a German-language university ourselves.", { x: MX, y: 5.9, w: CW, h: 0.45, fontSize: 17, italic: true, color: K.graphit });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 01:20–02:20\n\n" +
  "To study in Germany you usually need TDN 4 in all four parts of the TestDaF. The exam exists in two formats — digital and paper-based — each with its own rules: per-task timers, listening only once, no going back, or transferring answers to an answer sheet.\n\n" +
  "The hardest parts are writing and speaking — and that is exactly where learners get the least feedback, because someone has to read every text and listen to every recording. Most apps stop around B1. We know this problem from our own studies at the TAU."
);

// ======================================================================
// 4 · GAP — Eren
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC1 });
header(s, "WHAT'S OUT THERE", "The gap: serious about the exam, warm to learn with", "Eren Şimşek");
{
  const mx = MX, my = 1.95, mw = 6.6, mh = 4.7;
  card(s, mx, my, mw, mh, { name: "map" });
  const sx = mw / 760, sy = mh / 560;
  const P = (px, py) => [mx + px * sx, my + py * sy];
  const [gx, gy] = P(400, 60);
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: gx, y: gy, w: 300 * sx, h: 200 * sy, rectRadius: 0.12, fill: { color: K.marker, transparency: 45 }, line: { type: "none" } });
  tb(s, "THE GAP", { x: gx + 300 * sx - 1.05, y: gy + 200 * sy - 0.35, w: 0.95, h: 0.25, align: "right", fontSize: 10, bold: true, color: K.navy, charSpacing: 2 });
  s.addShape(pres.shapes.LINE, { x: P(40, 280)[0], y: P(40, 280)[1], w: 680 * sx, h: 0, line: { color: K.g300, width: 1 } });
  s.addShape(pres.shapes.LINE, { x: P(380, 40)[0], y: P(380, 40)[1], w: 0, h: 480 * sy, line: { color: K.g300, width: 1 } });
  tb(s, "Gamified", { x: P(44, 290)[0], y: P(44, 290)[1], w: 1.2, h: 0.25, fontSize: 11, color: K.g500 });
  tb(s, "Goal-oriented", { x: P(720, 290)[0] - 1.3, y: P(720, 290)[1], w: 1.3, h: 0.25, fontSize: 11, color: K.g500, align: "right" });
  tb(s, "Academic, serious", { x: P(392, 42)[0], y: P(392, 42)[1] - 0.05, w: 1.6, h: 0.25, fontSize: 11, color: K.g500 });
  tb(s, "Playful, childish", { x: P(392, 500)[0], y: P(392, 500)[1], w: 1.6, h: 0.25, fontSize: 11, color: K.g500 });
  const dots = [["Duolingo", 120, 430], ["Memrise", 200, 390], ["Babbel", 330, 240], ["Busuu", 300, 320], ["Speak / ELSA", 470, 330], ["Official exam sites", 560, 95]];
  dots.forEach(([n, px, py]) => {
    const [x, y] = P(px, py);
    s.addShape(pres.shapes.OVAL, { x: x - 0.07, y: y - 0.07, w: 0.14, h: 0.14, fill: { color: K.g500 }, line: { type: "none" } });
    tb(s, n, { x: x + 0.12, y: y - 0.13, w: 1.9, h: 0.26, fontSize: 12, color: K.g700 });
  });
  const [fx, fy] = P(560, 160);
  s.addShape(pres.shapes.OVAL, { x: fx - 0.13, y: fy - 0.13, w: 0.26, h: 0.26, fill: { color: K.tinte }, line: { type: "none" } });
  tb(s, "Fluencify", { x: fx + 0.2, y: fy - 0.2, w: 1.5, h: 0.4, fontFace: HEAD, fontSize: 17, bold: true, color: K.tinte, valign: "middle" });
  const fxo = 7.6, fw = W - MX - fxo;
  tb(s, "What our research found", { x: fxo, y: 1.95, w: fw, h: 0.4, fontFace: HEAD, fontSize: 20, bold: true });
  const finds = [
    ["Nobody shows TDN bands", "Every app shows A1–C1. None shows TestDaF's TDN 3 · 4 · 5 — our clearest differentiator."],
    ["Apps are childish, exam sites are dry", "Adults preparing for university sit in the empty middle."],
    ["AI scores are sold as “exact”", "We label every AI score as an estimate: KI-Einschätzung."],
  ];
  finds.forEach(([h, d], i) => {
    const y = 2.6 + i * 1.35;
    s.addShape(pres.shapes.OVAL, { x: fxo, y, w: 0.46, h: 0.46, fill: { color: K.tinte }, line: { type: "none" } });
    tb(s, String(i + 1), { x: fxo, y, w: 0.46, h: 0.46, fontFace: HEAD, fontSize: 16, bold: true, color: K.white, align: "center", valign: "middle" });
    tb(s, h, { x: fxo + 0.65, y: y - 0.02, w: fw - 0.65, h: 0.36, fontSize: 16, bold: true });
    tb(s, d, { x: fxo + 0.65, y: y + 0.36, w: fw - 0.65, h: 0.8, fontSize: 14, color: K.g700 });
  });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 02:20–03:10\n\n" +
  "Before designing anything we looked at the market. On this map, left is gamified and right is goal-oriented; top is academic, bottom is playful. The apps cluster in the gamified, playful corner; the official exam sites are serious but dry. The space in between is empty.\n\n" +
  "Three findings: nobody shows the TestDaF result bands TDN 3, 4, 5. Adults sit in the empty middle. And AI tools sell their scores as exact — we label every AI score 'KI-Einschätzung', an estimate."
);

// ======================================================================
// 5 · SOLUTION — Eren
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC1 });
header(s, "OUR IDEA", "Fluencify: from A1 to TestDaF-ready — alone or in class", "Eren Şimşek");
{
  const pillars = [
    ["Exam-true", "Both formats with their real rules: task timers, listening only once, no going back, answer-sheet time on paper.", "target", K.tinte],
    ["Honest AI", "Feedback on writing and speaking in under 60 seconds — always labelled “KI-Einschätzung”.", "sparkles", K.schreiben],
    ["A1 → C1 path", "Placement test, grammar explanations, flashcards and a daily plan for learners who start from zero.", "route", K.lesen],
    ["In the classroom", "Classes, homework, a results table, presentation mode and a live quiz on students' phones.", "school", K.sprechen],
  ];
  const cw = (CW - 3 * 0.3) / 4;
  pillars.forEach(([h, d, icon, color], i) => {
    const x = MX + i * (cw + 0.3), y = 1.95;
    card(s, x, y, cw, 3.4, { name: `pillar-${i}` });
    iconCircle(s, x + 0.28, y + 0.3, 0.7, color, icon);
    tb(s, h, { x: x + 0.28, y: y + 1.2, w: cw - 0.4, h: 0.45, fontFace: HEAD, fontSize: 18, bold: true });
    tb(s, d, { x: x + 0.28, y: y + 1.72, w: cw - 0.5, h: 1.55, fontSize: 14, color: K.g700 });
  });
  card(s, MX, 5.6, CW, 1.0, { fill: K.tinte50, line: null, name: "zero-cost" });
  iconCircle(s, MX + 0.28, 5.78, 0.64, K.tinte, "euro");
  tb(s, [
    { text: "€0 to run. ", options: { bold: true, color: K.tinte } },
    { text: "Only free, open-source and open-weight AI models. The interface is in German, so learners also learn through the app itself." },
  ], { x: MX + 1.15, y: 5.6, w: CW - 1.4, h: 1.0, fontSize: 15, valign: "middle" });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 03:10–04:20\n\n" +
  "Our answer is Fluencify, with four pillars. It is exam-true: both formats with their real rules. It gives honest AI feedback on writing and speaking in under a minute. It offers a path from A1 for people who start from zero. And it works in the classroom.\n\n" +
  "All of it runs at zero cost — we only use free and open models — and the whole interface is German, so the app itself is language practice."
);

// ======================================================================
// 6 · AGENDA — Eren
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC1 });
header(s, "TODAY'S ROUTE", "From the plan to the product — with five live demos", "Eren Şimşek");
{
  const stops = [
    ["00:00", "Idea & motivation", "Eren", "Problem, gap, idea", "compass", K.tinte],
    ["05:00", "Planning", "Emir", "Scrum, network plan, risks · demo", "calendar", K.tinte800],
    ["09:30", "Requirements", "Mert", "Use cases, your feedback · demo", "listchecks", K.tinte700],
    ["13:00", "Architecture & AI", "Muhammed", "Diagrams, AI, classroom · 2 demos", "server", K.schreiben],
    ["19:00", "Results: exam practice", "Ali", "Lesen, simulation, paper · demo", "lesen", K.lesen],
    ["22:30", "Results & tests", "Kayra", "Hören, Sprechen, test cases · demo", "flask", K.hoeren],
    ["26:30", "Results & conclusion", "Eren", "Requirements, team, outlook", "award", K.g700],
  ];
  const n = stops.length, step = CW / n, d = 0.78, cy = 2.35;
  s.addShape(pres.shapes.LINE, { x: MX + step / 2, y: cy + d / 2, w: step * (n - 1), h: 0, line: { color: K.tinte200, width: 2 } });
  stops.forEach(([t, h, who, desc, icon, color], i) => {
    const cx = MX + step * i + step / 2;
    iconCircle(s, cx - d / 2, cy, d, color, icon);
    tb(s, t, { x: cx - step / 2, y: cy + d + 0.18, w: step, h: 0.3, fontSize: 12, bold: true, color: K.tinte, align: "center" });
    tb(s, h, { x: cx - step / 2 + 0.05, y: cy + d + 0.5, w: step - 0.1, h: 0.62, fontFace: HEAD, fontSize: 15, bold: true, align: "center" });
    tb(s, who, { x: cx - step / 2, y: cy + d + 1.12, w: step, h: 0.3, fontSize: 13, bold: true, color: K.g700, align: "center" });
    tb(s, desc, { x: cx - step / 2 + 0.08, y: cy + d + 1.45, w: step - 0.16, h: 0.7, fontSize: 11.5, color: K.g500, align: "center" });
  });
  card(s, MX, 5.75, CW, 0.9, { fill: K.white, name: "accounts" });
  tb(s, [{ text: "DEMO ACCOUNTS", options: { bold: true, color: K.tinte, charSpacing: 2, breakLine: true } }, { text: "all data is fictional", options: { color: K.g500, fontSize: 11 } }], { x: MX + 0.3, y: 5.75, w: 2.2, h: 0.9, fontSize: 11, valign: "middle" });
  const acc = [["Lena", "new learner, A1", K.lesen], ["Deniz", "B2, exam soon", K.sprechen], ["Frau Weber", "teacher, 9 learners", K.tinte]];
  acc.forEach(([n2, r, c], i) => {
    const x = MX + 2.85 + i * 3.1;
    s.addShape(pres.shapes.OVAL, { x, y: 6.07, w: 0.26, h: 0.26, fill: { color: c }, line: { type: "none" } });
    tb(s, [{ text: n2 + " ", options: { bold: true } }, { text: "· " + r, options: { color: K.g500 } }], { x: x + 0.38, y: 5.95, w: 2.65, h: 0.5, fontSize: 14, valign: "middle" });
  });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 04:20–05:00\n\n" +
  "Here is our route. Emir and Mert show how we planned: Scrum, the network plan, risks, requirements and use cases. Muhammed shows the architecture and the AI. Then Ali and Kayra show results and how we tested them, and I close with the requirements table and our conclusion. Every part has a live demo with three fictional users: Lena, Deniz and Frau Weber. Emir, over to you.\n\n" +
  "HANDOVER → Emir."
);

// ======================================================================
// 7 · EMIR — Scrum
// ======================================================================
const SEC2 = "2 · Planning (Emir, Mert)";
pres.addSection({ title: SEC2 });
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC2 });
header(s, "PLANNING · SCRUM", "Six sprints: concept first, then a demo sprint", "Emir Tuna Yar · 05:00");
{
  // sprint timeline (Oct – Dec)
  const x0 = MX, wT = CW, y0 = 1.95;
  const d0 = Date.UTC(2026, 9, 5), d1 = Date.UTC(2026, 11, 28);
  const X = (y, m, d) => x0 + ((Date.UTC(y, m - 1, d) - d0) / (d1 - d0)) * wT;
  const sprints = [
    ["Sprint 1", [2026, 10, 5], [2026, 10, 18], "Requirements, plan", K.tinte200, K.navy],
    ["Sprint 2", [2026, 10, 19], [2026, 11, 1], "UI/UX design (Figma)", K.tinte300, K.navy],
    ["Sprint 3", [2026, 11, 2], [2026, 11, 15], "AI & audio feasibility", K.tinte400, K.white],
    ["Sprint 4", [2026, 11, 16], [2026, 11, 29], "Technical design", K.tinte, K.white],
    ["Sprint 5", [2026, 11, 30], [2026, 12, 13], "Build: phases P00–P22", K.tinte800, K.white],
    ["Sprint 6", [2026, 12, 14], [2026, 12, 27], "Demo sprint, tests", K.navy, K.white],
  ];
  sprints.forEach(([n, a, b, t, f, c], i) => {
    const xa = X(...a), xb = X(...b) + (wT / ((d1 - d0) / 86400000));
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: xa, y: y0, w: xb - xa - 0.05, h: 0.95, rectRadius: 0.08, fill: { color: f }, line: { type: "none" }, objectName: `sprint-${i + 1}` });
    tb(s, [{ text: n, options: { bold: true, breakLine: true } }, { text: t, options: { fontSize: 10.5 } }], { x: xa + 0.08, y: y0, w: xb - xa - 0.2, h: 0.95, fontSize: 12, color: c, valign: "middle" });
  });
  const ms = [["MS1", [2026, 10, 18]], ["MS2", [2026, 11, 22]], ["Code freeze", [2026, 12, 17]], ["MS3", [2026, 12, 20]]];
  ms.forEach(([n, d], i) => {
    const x = X(...d);
    s.addShape(pres.shapes.DIAMOND, { x: x - 0.11, y: y0 + 1.07, w: 0.22, h: 0.22, fill: { color: K.marker }, line: { color: K.navy, width: 0.75 } });
    const lab = `${n} · ${String(d[2]).padStart(2, "0")}.${d[1]}.`;
    if (i === 2) tb(s, lab, { x: x - 1.85, y: y0 + 1.06, w: 1.7, h: 0.25, fontSize: 10.5, bold: true, color: K.navy, align: "right" });
    else if (i === 3) tb(s, lab, { x: x - 1.2, y: y0 + 1.32, w: 1.31, h: 0.25, fontSize: 10.5, bold: true, color: K.navy, align: "right" });
    else tb(s, lab, { x: x - 0.6, y: y0 + 1.32, w: 1.2, h: 0.25, fontSize: 10.5, bold: true, color: K.navy, align: "center" });
  });
  // three cards
  const cy = 3.75, chh = 2.85, cw = (CW - 2 * 0.3) / 3;
  const cards3 = [
    ["Backlogs", "listchecks", K.tinte, [
      "Product backlog in the course template: 42 items, each with story points (MS2)",
      "Sprint backlogs for Sprints 1–4 in the course template (MS1, MS2)",
      "From Sprint 5: backlog split into 24 phase files with task IDs and acceptance criteria",
    ]],
    ["How we worked", "gitbranch", K.tinte800, [
      "Live board (STATUS.md): who works on which task",
      "Own Git branch per person; pull request, review and CI before main",
      "Handover notes at the end of every work window",
    ]],
    ["Demo sprint 14.–17.12", "timer", K.navy, [
      "7 parallel streams with fixed folders",
      "Daily deadlines, code freeze 17.12 12:00, test day 13–18 h",
      "AI-assisted coding (Claude Code); every change reviewed",
    ]],
  ];
  cards3.forEach(([t, icon, c, items], i) => {
    const x = MX + i * (cw + 0.3);
    card(s, x, cy, cw, chh, { name: `scrum-${i}` });
    iconCircle(s, x + 0.25, cy + 0.22, 0.55, c, icon);
    tb(s, t, { x: x + 0.95, y: cy + 0.22, w: cw - 1.15, h: 0.55, fontFace: HEAD, fontSize: 16, bold: true, valign: "middle" });
    tb(s, bullets(items, { gap: 6 }), { x: x + 0.25, y: cy + 0.92, w: cw - 0.45, h: chh - 1.0, fontSize: 12.5, color: K.g700 });
  });
}
s.addNotes(
  "SPEAKER: Emir Tuna Yar · 05:00–06:10\n\n" +
  "Thanks, Eren. I was our Scrum Master. We worked in two-week sprints. Sprints 1 to 4 were concept work: requirements and the project plan for Milestone 1, the UI design in Figma, feasibility tests for the AI and the audio, and the technical design for Milestone 2. Our product backlog had 42 items, each with story points — that was your feedback on Milestone 1.\n\n" +
  "From Sprint 5 we built the product. We split the backlog into 24 phase files; every task has an ID like P04-T02 and an acceptance criterion. A live board shows who works on what, everyone works on their own Git branch, and nothing reaches main without a pull request, a review and green tests. The last sprint was a demo sprint with seven parallel streams, a code freeze yesterday at noon and a full test day. We also used an AI coding assistant, Claude Code — every change still went through review and CI.\n\n" +
  "CHECK BEFORE PRESENTING: sprint names and numbers come from our MS2 backlog file."
);

// ======================================================================
// 8 · EMIR — MPM network + Soll-Ist
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC2 });
header(s, "PLANNING · MPM NETWORK PLAN", "Critical path held — but the build came late", "Emir Tuna Yar · 06:10");
{
  const N = {
    A: ["Idee", 0, 5, 5, 0, 0, 5, 0, 1, 1], B: ["Anforder.", 5, 10, 15, 5, 0, 15, 1, 0, 1], C: ["Technik", 5, 9, 14, 6, 1, 15, 1, 2, 0],
    D: ["Planung", 15, 5, 20, 15, 0, 20, 2, 1, 1], MS1: ["MS1", 20, 0, 20, 20, 0, 20, 3, 1, 1],
    E: ["UI/UX", 20, 10, 30, 26, 6, 36, 4, 0, 0], F: ["Backend", 20, 10, 30, 20, 0, 30, 4, 2, 1],
    G: ["Frontend", 30, 7, 37, 36, 6, 43, 5, 0, 0], I: ["Audio", 30, 10, 40, 36, 6, 46, 5, 1, 0], H: ["KI-Text", 30, 12, 42, 30, 0, 42, 5, 2, 1],
    J: ["MS2-Doku", 40, 5, 45, 46, 6, 51, 6, 0, 0], L: ["Integr.", 42, 8, 50, 43, 1, 51, 6, 1, 0], K: ["Übungen", 42, 9, 51, 42, 0, 51, 6, 2, 1],
    MS2: ["MS2", 45, 0, 45, 51, 6, 51, 7, 0, 0], M: ["Tests", 51, 8, 59, 51, 0, 59, 8, 1, 1], Nn: ["Abschluss", 59, 5, 64, 59, 0, 64, 9, 1, 1],
    MS3: ["MS3", 64, 0, 64, 64, 0, 64, 10, 1, 1],
  };
  const nw = 0.92, nh = 0.8, xs = (CW - nw) / 10, ys = 0.93, y0 = 1.92;
  const pos = (k) => { const v = N[k]; return { x: MX + v[7] * xs, y: y0 + v[8] * ys }; };
  const crit = (k) => N[k][9] === 1;
  const edges = [["A", "B"], ["A", "C"], ["B", "D"], ["C", "D"], ["D", "MS1"], ["MS1", "E"], ["MS1", "F"], ["E", "G"], ["F", "H"], ["F", "I"], ["G", "J"], ["I", "J"], ["J", "MS2"], ["H", "K"], ["G", "L"], ["H", "L"], ["K", "M"], ["L", "M"], ["MS2", "M"], ["M", "Nn"], ["Nn", "MS3"]];
  edges.forEach(([a, b]) => {
    const p = pos(a), q = pos(b);
    const c = crit(a) && crit(b) && !(a === "MS1" && b === "E") ? K.korrektur : K.g300;
    line(s, p.x + nw, p.y + nh / 2, q.x, q.y + nh / 2, { color: c, width: c === K.korrektur ? 1.75 : 1, end: "triangle" });
  });
  Object.keys(N).forEach((k) => {
    const v = N[k], p = pos(k), isMs = k.startsWith("MS");
    s.addShape(pres.shapes.RECTANGLE, { x: p.x, y: p.y, w: nw, h: nh, fill: { color: isMs ? K.marker : K.white }, line: { color: crit(k) ? K.korrektur : K.g300, width: crit(k) ? 1.75 : 0.75 }, objectName: `node-${k}` });
    line(s, p.x, p.y + 0.24, p.x + nw, p.y + 0.24, { color: K.g100, width: 0.75 });
    line(s, p.x, p.y + nh - 0.24, p.x + nw, p.y + nh - 0.24, { color: K.g100, width: 0.75 });
    const tri = (a, b, c, yy) => [a, b, c].forEach((t, j) => label(s, String(t), p.x + j * (nw / 3), yy, nw / 3, { size: 10, align: "center", h: 0.24, color: K.g700 }));
    tri(v[1], v[2], v[3], p.y);
    tri(v[4], v[5], v[6], p.y + nh - 0.24);
    label(s, (k === "Nn" ? "N " : k.startsWith("MS") ? "" : k + " ") + v[0], p.x, p.y + 0.24, nw, { size: 10, align: "center", h: nh - 0.48, color: K.navy, extra: { bold: true } });
  });
  // legend
  label(s, "Node: FAT | D | FET  ·  name  ·  SAT | PZ | SET   (working days from 21.09.)", MX, 4.72, 7.0, { size: 10, color: K.g500 });
  s.addShape(pres.shapes.LINE, { x: 8.6, y: 4.84, w: 0.45, h: 0, line: { color: K.korrektur, width: 1.75 } });
  label(s, "critical path · 64 AT", 9.12, 4.72, 2.0, { size: 10, color: K.g500 });
  // Soll-Ist cards
  const cy = 5.12, chh = 1.6, cw = (CW - 2 * 0.3) / 3;
  const sc = [
    ["PLAN (MS2, 20.11.)", K.tinte, "Build F–L in Oct–Nov, tests (M) 01.–10.12, MS3 on 17.12 with 1 day reserve."],
    ["ACTUAL", K.schreiben, "MS1 and MS2 on time. The final code base was written 07.–17.12 (git: 238 commits); presentation 18.12, documentation 20.12."],
    ["DEVIATION & REACTION", K.korrektur, "The build started late, so K, L, M and N ran in parallel. We kept the date by splitting work into phases and cutting scope."],
  ];
  sc.forEach(([t, c, d], i) => {
    const x = MX + i * (cw + 0.3);
    card(s, x, cy, cw, chh, { name: `sollist-${i}` });
    tb(s, t, { x: x + 0.22, y: cy + 0.14, w: cw - 0.4, h: 0.26, fontSize: 11, bold: true, color: c, charSpacing: 1.5 });
    tb(s, d, { x: x + 0.22, y: cy + 0.45, w: cw - 0.4, h: chh - 0.55, fontSize: 12.5, color: K.g700 });
  });
}
s.addNotes(
  "SPEAKER: Emir Tuna Yar · 06:10–07:20\n\n" +
  "This is our MPM network plan, the same one we handed in for Milestone 2, now in its final state. Each node shows earliest start, duration and earliest finish on top, and latest start, buffer and latest finish below, in working days. The red line is the critical path: requirements, planning, backend, AI text analysis, exercise logic, tests and the final phase — 64 working days.\n\n" +
  "Plan versus actual in three sentences: Milestones 1 and 2 were on time. The build started later than planned — all the code in our final repository was written between the 7th and the 17th of December — so exercise logic, integration, tests and documentation ran in parallel. We still met the deadline because we split the work into small phases with acceptance criteria, worked in seven parallel branches and cut the scope to what we could test.\n\n" +
  "CHECK BEFORE PRESENTING: the team agrees with this wording (Eren)."
);

// ======================================================================
// 9 · EMIR — risks in retrospect
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC2 });
header(s, "PLANNING · RISKS IN RETROSPECT", "Three of four risks happened — we were ready", "Emir Tuna Yar · 07:20");
{
  const sz = 11.5;
  const rows = [
    ["R1", "AI API fails or is overloaded (MS2: Hugging Face)", stCell("yes", sz), "Free tiers throttle: one provider answered every 2nd call with 429; first chain only 12/20 runs within 60 s.", "Provider-independent gateway with a fallback chain, a 60 s budget, cache and offline demo mode → 20/20 within 60 s."],
    ["R2", "Wrong or misleading AI feedback", stCell("partly", sz), "Models invented errors and sometimes broke the JSON format.", "Rules first (LanguageTool), schema check + one repair, calibration 12/12 within ±1 band, “KI-Einschätzung” label."],
    ["R3", "Browser audio formats, CPU time for Whisper", stCell("partly", sz), "Safari records mp4; local Whisper was slow on CPU.", "ffmpeg → 16 kHz WAV for every format; cloud Whisper with local faster-whisper as fallback."],
    ["R4", "Delay on the critical path", stCell("yes", sz), "The build started later than planned.", "Demo sprint with 7 streams, code freeze, scope cut to showcase versions."],
    ["R5", "New: seven people in one code base at once", stCell("yes", sz), "Merge conflicts in migrations and translation files.", "Own branch, folder ownership, migration naming rule, one person merges."],
  ];
  table(s, ["ID", "Risk from MS2", "Occurred?", "What happened", "Our response"], rows, { x: MX, y: 1.95, w: CW, colW: [0.55, 2.6, 1.15, 3.55, 4.08], size: sz, rowH: [0.38, 0.85, 0.85, 0.72, 0.72, 0.72], name: "risk-table" });
  tb(s, "Owners in MS2: R1 Bağ · R2 Yaşa · R3 Şimşek · R4 Yar. Exposure (RE = P × L) and the full list are in the documentation.", { x: MX, y: 6.35, w: CW, h: 0.3, fontSize: 11, italic: true, color: K.g500 });
}
s.addNotes(
  "SPEAKER: Emir Tuna Yar · 07:20–08:10\n\n" +
  "In Milestone 2 we named four risks. Looking back: R1, the AI API failing, really happened — free tiers limit requests. Because we had planned for it, we built a gateway that switches to the next free provider; now 20 of 20 runs finish within 60 seconds. R2, wrong AI feedback, partly happened; Muhammed will show how we handle it. R3, browser audio formats, partly happened and was solved with ffmpeg. R4, the delay on the critical path — I owned that one — happened, and our answer was the demo sprint and cutting scope. And one risk we had not foreseen: seven people changing the same code at the same time. Clear rules for branches and folders solved it.\n\n" +
  "Then: 'Now let me show you the first thing a new learner sees.' Switch to the Lena browser profile."
);

demoSlide({
  section: SEC2,
  title: "Lena's first visit",
  minutes: "1.5 MIN",
  speaker: "Emir Tuna Yar · placement test (built by Emir)",
  account: "Lena · demo.lernende@example.de",
  steps: [
    ["Übersicht", "The empty dashboard suggests the Einstufungstest"],
    ["Einstufungstest → start", "Answer 2–3 questions; the level block adapts"],
    ["Erklärungen → „Konnektoren“", "Rule, table, „Merke“ box, mini check"],
  ],
  watch: "55 original questions · starts at A2 · ≥ 60 % → up, < 40 % → down · result: „Orientierung, kein offizielles Ergebnis“.",
  notes:
    "SPEAKER: Emir Tuna Yar · 08:10–09:30 (live demo, browser profile: Lena)\n\n" +
    "Besides Scrum, I built the placement test and wrote its 55 questions. It starts at A2 with five questions; 60 percent or more moves you up a level, under 40 percent down; after at most four blocks you get your level. Scoring is rule-based — no AI — and the result honestly says it is an orientation.\n\n" +
    "1. Übersicht: Lena has no history, so the dashboard suggests the placement test.\n" +
    "2. Start the Einstufungstest, answer two or three questions. Don't finish the test.\n" +
    "3. Erklärungen → Konnektoren: rule, table, Merke box; answer one mini-check question.\n\n" +
    "If something fails: stay on the slide and explain — never debug live.\n\n" +
    "HANDOVER → Mert: 'Before we built any of this, we wrote down what it must do. Mert.' Switch back to the slides.",
});

// ======================================================================
// 11 · MERT — use cases
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC2 });
header(s, "PLANNING · REQUIREMENTS & USE CASES", "18 requirements, 13 use cases, three actors", "Mert Oğuz Mirzaoğlu · 09:30");
{
  // left info column
  const stats = [["12", "functional requirements, each with an acceptance criterion"], ["6", "non-functional, each with a target value and a test method"], ["13", "use cases — each with a behaviour diagram and a test case"]];
  stats.forEach(([n2, l], i) => {
    const y = 1.95 + i * 1.18;
    card(s, MX, y, 2.7, 1.03, { fill: K.tinte50, line: null, name: `req-stat-${i}` });
    tb(s, n2, { x: MX + 0.2, y, w: 0.85, h: 1.03, fontFace: HEAD, fontSize: 32, bold: true, color: K.tinte, valign: "middle" });
    tb(s, l, { x: MX + 1.0, y, w: 1.6, h: 1.03, fontSize: 11, color: K.g700, valign: "middle" });
  });
  tb(s, "Use case names in German, as in the product and our documentation.", { x: MX, y: 5.6, w: 2.7, h: 0.8, fontSize: 11, italic: true, color: K.g500 });

  // diagram
  const bx = 4.75, by = 1.95, bw = 6.05, bh = 4.75;
  s.addShape(pres.shapes.RECTANGLE, { x: bx, y: by, w: bw, h: bh, fill: { color: K.white }, line: { color: K.g300, width: 1 }, objectName: "system-boundary" });
  label(s, "Fluencify", bx + 0.12, by + 0.06, 2, { size: 11, color: K.navy, extra: { bold: true } });
  const oval = (x, y, w, t, c) => {
    s.addShape(pres.shapes.OVAL, { x, y, w, h: 0.4, fill: { color: c ?? K.tinte50 }, line: { color: K.tinte, width: 0.75 } });
    tb(s, t, { x: x + 0.05, y, w: w - 0.1, h: 0.4, fontSize: 10.5, color: K.navy, align: "center", valign: "middle" });
    return { l: x, r: x + w, cy: y + 0.2, cx: x + w / 2, t: y, b: y + 0.4 };
  };
  const actor = (x, y, name, icon, c, above) => {
    iconCircle(s, x + 0.2, y, 0.55, c, icon);
    tb(s, name, { x: x - 0.075, y: above ? y - 0.36 : y + 0.6, w: 1.1, h: 0.45, fontSize: 10.5, bold: true, color: K.graphit, align: "center" });
    return { x: x + 0.475, y: y + 0.275 };
  };
  const uc1 = oval(bx + 1.6, by + 0.38, 2.85, "UC-1 Registrieren & anmelden");
  const left = ["UC-2 Einstufungstest ablegen", "UC-3 Lesen & Hören üben", "UC-4 Prüfungssimulation", "UC-5 Karteikarten lernen", "UC-6 Fortschritt einsehen", "UC-7 Hausaufgabe bearbeiten", "UC-8 Live-Quiz mitspielen", "UC-9 Schreiben + KI-Feedback", "UC-10 Sprechen + KI-Feedback"];
  const lo = left.map((t, i) => oval(bx + 0.22, by + 1.0 + i * 0.41, 2.95, t, i >= 7 ? K.papier100 : undefined));
  const right = ["UC-11 Klassen & Hausaufgaben", "UC-12 Aufgabe präsentieren", "UC-13 Live-Quiz durchführen"];
  const ro = right.map((t, i) => oval(bx + 3.42, by + 1.0 + i * 0.62, 2.45, t));
  // actors
  const L = actor(3.62, 3.55, "Lernende:r", "user", K.marker, true);
  const T = actor(11.08, 2.2, "Lehrkraft", "school", K.tinte);
  const KI = actor(11.08, 5.0, "KI-Dienste «system»", "bot", K.g700);
  // learner lines
  line(s, L.x + 0.3, L.y, uc1.l + 0.2, uc1.cy, { color: K.g500, width: 0.9 });
  lo.forEach((o) => line(s, L.x + 0.3, L.y, o.l, o.cy, { color: K.g500, width: 0.9 }));
  // teacher lines
  line(s, T.x - 0.3, T.y - 0.1, uc1.r, uc1.cy, { color: K.g500, width: 0.9 });
  ro.forEach((o) => line(s, T.x - 0.3, T.y, o.r, o.cy, { color: K.g500, width: 0.9 }));
  // KI lines
  [lo[7], lo[8]].forEach((o) => line(s, KI.x - 0.3, KI.y, o.r, o.cy, { color: K.g500, width: 0.9, dash: false }));
}
s.addNotes(
  "SPEAKER: Mert Oğuz Mirzaoğlu · 09:30–10:40\n\n" +
  "Thanks, Emir. Before writing code we wrote down what Fluencify must do: 12 functional requirements, each with an acceptance criterion, and 6 non-functional ones — like response time or security — each with a target value and a test method. Eren will show at the end which of them we reached.\n\n" +
  "From the requirements we derived 13 use cases with three actors. The learner, on the left, has most of them: placement test, practice, simulation, flashcards, homework, the live quiz, and writing and speaking with AI feedback. The teacher, on the right, manages classes, presents tasks and runs the live quiz. And the external AI services take part in the two AI use cases. In our documentation every use case has a table, an activity, state or sequence diagram with error paths, and a test case."
);

// ======================================================================
// 12 · MERT — your feedback implemented / where content comes from
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC2 });
header(s, "PLANNING · YOUR FEEDBACK, IMPLEMENTED", "Where the learning content comes from", "Mert Oğuz Mirzaoğlu · 10:40");
{
  // pipeline
  const steps = [
    ["Team writes", "4 authors: grammar, vocabulary, Lesen/Schreiben, Hören/Sprechen", "schreiben", K.tinte],
    ["Common schema", "YAML files, checked automatically in CI", "listchecks", K.tinte800],
    ["Second reviewer", "status “approved” only after review", "users", K.lesen],
    ["Audio with Piper", "open-source TTS voices for Hören", "audio", K.hoeren],
    ["On the platform", "192 files: tasks, cards, tests, explanations", "monitor", K.navy],
  ];
  const sw = (CW - 4 * 0.2) / 5, y = 1.95, h = 2.0;
  steps.forEach(([t, d, icon, c], i) => {
    const x = MX + i * (sw + 0.2);
    card(s, x, y, sw, h, { name: `content-step-${i}` });
    iconCircle(s, x + 0.22, y + 0.2, 0.52, c, icon);
    tb(s, t, { x: x + 0.22, y: y + 0.82, w: sw - 0.35, h: 0.34, fontSize: 13.5, bold: true });
    tb(s, d, { x: x + 0.22, y: y + 1.16, w: sw - 0.35, h: 0.78, fontSize: 11, color: K.g700 });
  });
  tb(s, "No official TestDaF material is copied — we imitate the formats and write our own texts.", { x: MX, y: 4.05, w: CW, h: 0.32, fontSize: 12.5, italic: true, color: K.graphit });
  // feedback rows
  const fb = [
    ["MS1 feedback: “Where do the learning contents come from? Who writes the exercises and audio texts?”", "The pipeline above — a content team of four, schema checks and review."],
    ["MS1 feedback: “Do you need a Lehrkraft or Admin role?”", "Yes: the role Lehrkraft with classes, homework and live quiz; Admin exists in the data model."],
    ["MS1 feedback: “Story points for every product-backlog item; account deletion is functional”", "Done in MS2: SP on all 42 items; account deletion became FA-07."],
  ];
  fb.forEach(([q, a], i) => {
    const yy = 4.5 + i * 0.73;
    card(s, MX, yy, CW, 0.63, { fill: i % 2 ? K.white : K.tinte50, line: null, name: `feedback-${i}` });
    tb(s, q, { x: MX + 0.2, y: yy, w: 6.2, h: 0.63, fontSize: 11.5, color: K.g700, valign: "middle", italic: true });
    s.addImage({ path: A("ic-arrow.png"), x: MX + 6.5, y: yy + 0.2, w: 0.22, h: 0.22 });
    tb(s, a, { x: MX + 6.85, y: yy, w: CW - 7.0, h: 0.63, fontSize: 12, bold: true, color: K.navy, valign: "middle" });
  });
}
s.addNotes(
  "SPEAKER: Mert Oğuz Mirzaoğlu · 10:40–11:30\n\n" +
  "Your most important feedback on Milestone 1 was: where does the content come from? Here is our answer. Four of us are the content team: Emir writes grammar, I write vocabulary — the 150 flashcards — Ali writes Lesen and Schreiben, Kayra Hören and Sprechen. Every task is a file in a common format that CI checks automatically. A second person reviews it before it goes live. Listening audio is generated with Piper, an open-source voice. Today there are 192 content files. We never copy official TestDaF material.\n\n" +
  "Your other feedback: yes, we added the teacher role — Muhammed will show it. And story points and account deletion as a functional requirement were already fixed in Milestone 2. Now, let me show you what I built."
);

demoSlide({
  section: SEC2,
  title: "Deniz's daily routine",
  minutes: "1.5 MIN",
  speaker: "Mert Oğuz Mirzaoğlu · daily plan & flashcards (built by Mert)",
  account: "Deniz · demo.fortgeschritten@example.de",
  steps: [
    ["Übersicht → „Heute für Sie“", "Suggestions with a reason each, plus the streak"],
    ["Karteikarten → „Hochschule und Studium“", "Deck progress, cards due today"],
    ["Wiederholen", "Flip 3 cards, rate „Gewusst“ or „Nochmal“"],
  ],
  watch: "Leitner boxes: „Gewusst“ → the card returns after 1, 3, 7, 14 or 30 days; „Nochmal“ → back to the start. 6 decks, 150 cards.",
  notes:
    "SPEAKER: Mert Oğuz Mirzaoğlu · 11:30–13:00 (live demo, browser profile: Deniz)\n\n" +
    "The hardest part of learning a language is coming back tomorrow. So the first thing a learner sees is 'Heute für Sie' — today's to-do list, every suggestion with a reason.\n\n" +
    "1. Übersicht: read one suggestion and its reason out loud; point at the streak.\n" +
    "2. Karteikarten → Hochschule und Studium: progress, cards due.\n" +
    "3. Wiederholen: flip three cards (space bar); rate one 'Nochmal' to show it comes back.\n\n" +
    "HANDOVER → Muhammed: 'That was the plan and the content. How is it built? Muhammed.' Switch back to the slides.",
});

// ======================================================================
// 14 · MUHAMMED — architecture (deployment)
// ======================================================================
const SEC3 = "3 · Architecture & AI (Muhammed)";
pres.addSection({ title: SEC3 });
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC3 });
header(s, "IMPLEMENTATION · ARCHITECTURE", "One command starts it all: docker compose up", "Muhammed Eren Bağ · 13:00");
{
  const box = (x, y, w, h, title, sub, o = {}) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: o.fill ?? K.white }, line: { color: o.line ?? K.tinte, width: 1, dashType: o.dash ? "dash" : "solid" }, objectName: o.name });
    tb(s, [{ text: title, options: { bold: true, fontSize: 13, color: o.tc ?? K.navy, breakLine: true } }, { text: sub, options: { fontSize: 10.5, color: o.sc ?? K.g700 } }], { x: x + 0.12, y: y + 0.06, w: w - 0.24, h: h - 0.12, valign: "top" });
  };
  // client
  box(MX, 2.35, 1.95, 1.25, "Client", "Browser on laptop or phone (German UI)", { name: "client" });
  // server node
  s.addShape(pres.shapes.RECTANGLE, { x: 2.95, y: 1.95, w: 7.25, h: 4.05, fill: { color: K.tinte50 }, line: { color: K.navy, width: 1.25 }, objectName: "server-node" });
  label(s, "«device» Server · Docker Compose", 3.08, 2.0, 4.5, { size: 11, color: K.navy, extra: { bold: true } });
  box(3.15, 2.35, 2.05, 1.25, "web", "Next.js 16 · React 19 · next-intl", { name: "c-web" });
  box(5.5, 2.35, 4.5, 1.65, "api · FastAPI (Python 3.12)", "REST/JSON + WebSocket · modules: auth · catalog · attempts · submissions · exams · papier · classes · quiz · cards · placement · progress · erklaerungen", { name: "c-api" });
  box(3.15, 4.55, 2.05, 1.0, "db", "PostgreSQL 16 · data + job queue", { name: "c-db" });
  box(5.5, 4.55, 2.1, 1.0, "worker", "AI jobs · LLM & STT gateways", { name: "c-worker", fill: K.navy, line: K.navy, tc: K.white, sc: K.tinte100 });
  box(7.9, 4.55, 2.1, 1.0, "languagetool", "rule-based grammar check", { name: "c-lt" });
  label(s, "optional: stt-local (faster-whisper) · tools (content check, Piper TTS)", 3.15, 5.66, 6.9, { size: 10.5, color: K.g500 });
  // external
  box(10.5, 1.95, W - MX - 10.5, 4.05, "Free AI providers", "internet, free tiers\n\nLLM: Groq · Cloudflare · OpenRouter\n\nSTT: Groq Whisper\n\nFallback: local Ollama and faster-whisper", { name: "external", fill: K.white, line: K.g300 });
  // edges
  line(s, MX + 1.95, 2.97, 3.15, 2.97, { end: "triangle", color: K.navy }); label(s, "HTTP", MX + 1.98, 2.7, 1.0, { size: 10 });
  line(s, 5.2, 2.97, 5.5, 2.97, { end: "triangle", color: K.navy });
  line(s, 5.8, 4.0, 4.6, 4.55, { end: "triangle", color: K.navy }); label(s, "SQL", 4.3, 4.06, 0.6, { size: 10 });
  line(s, 5.5, 5.05, 5.2, 5.05, { end: "triangle", color: K.navy });
  line(s, 7.6, 5.05, 7.9, 5.05, { end: "triangle", color: K.navy });
  line(s, 6.55, 4.55, 6.55, 4.25, { color: K.navy }); line(s, 6.55, 4.25, 10.5, 4.25, { end: "triangle", color: K.navy }); label(s, "HTTPS · JSON", 8.55, 4.01, 1.4, { size: 10, h: 0.22 });
  // decisions
  card(s, MX, 6.15, CW, 0.62, { fill: K.white, name: "decisions" });
  tb(s, [
    { text: "Why: ", options: { bold: true, color: K.tinte } },
    { text: "one deployable unit for a team of seven, no microservices · slow AI jobs in a worker, so pages never freeze · PostgreSQL also serves as the job queue · every AI call goes through one gateway." },
  ], { x: MX + 0.2, y: 6.15, w: CW - 0.4, h: 0.62, fontSize: 12, valign: "middle" });
}
s.addNotes(
  "SPEAKER: Muhammed Eren Bağ · 13:00–14:00\n\n" +
  "Thanks, Mert. This is our deployment diagram — the software as it runs today, not a plan. Everything runs in Docker Compose; one command starts it. The browser talks to the Next.js web app, which calls our FastAPI backend over REST and, for the live quiz, WebSocket. The API is split into modules, one per feature. PostgreSQL stores the data and also acts as our job queue.\n\n" +
  "Anything slow — AI feedback, speech recognition — goes into that queue, and a separate worker processes it, so the page never freezes. The worker first asks LanguageTool, a rule-based grammar checker in its own container, and then calls the free AI providers on the internet through our gateway. If all of them fail, there are local fallbacks.\n\n" +
  "Why this design? For a team of seven, one deployable unit is easier than microservices — the same decision we justified in Milestone 2."
);

// ======================================================================
// 15 · MUHAMMED — class diagram: submissions & AI feedback
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC3 });
header(s, "IMPLEMENTATION · CLASS DIAGRAM", "“Einreichung & KI-Feedback” — as in the code", "Muhammed Eren Bağ · 14:00");
{
  const sub = classBox(s, MX, 1.95, 3.2, "Submission", "entity", [
    "+id: UUID", "+attempt_id: UUID", "+kind: str  {writing | speaking}", "+text: str [0..1]", "+transcript: str [0..1]", "+status: str  {queued … done | failed}", "+attempts_count: int",
  ], [], { name: "cls-submission" });
  const fbk = classBox(s, 4.4, 1.95, 3.0, "Feedback", "entity", [
    "+score: int [0..1]  {0–5}", "+criteria: JSON", "+summary: str [0..1]", "+provider: str", "+model: str", "+latency_ms: int", "+from_cache: bool",
  ], [], { name: "cls-feedback" });
  const sm = classBox(s, MX, 4.75, 3.2, "SpeechMetricsRow", "entity", [
    "+words_per_minute: float", "+long_pause_count: int", "+fluency_band: str",
  ], ["+from_metrics(id, m): SpeechMetricsRow"], { name: "cls-speech" });
  const ea = classBox(s, 4.4, 4.75, 3.0, "ErrorAnnotation", "entity", [
    "+start: int", "+end: int", "+category: str", "+source: str  {languagetool | llm}",
  ], [], { name: "cls-annotation" });
  const q = classBox(s, 7.85, 1.95, 4.78, "queue", "module", [], [
    "+claim_next_job(db): Submission [0..1]", "+run_job(db, sub): None", "+requeue_failed(db, sub): None",
  ], { name: "cls-queue", head: K.papier100 });
  const wp = classBox(s, 7.85, 3.55, 4.78, "writing_pipeline", "module", [], [
    "+precheck(text): int", "+evaluate_writing(task, text): Feedback", "+merge_annotations(lt, llm): list[Annotation]",
  ], { name: "cls-pipeline", head: K.papier100 });
  const gw = classBox(s, 7.85, 5.15, 2.4, "LLMGateway", null, ["-providers: list[ProviderConfig]", "-cache: LLMCache"], ["+complete_json(…): LLMResult"], { name: "cls-gateway" });
  const lt = classBox(s, 10.45, 5.15, 2.18, "LanguageToolClient", null, ["-base_url: str"], ["+check(text): list[LTIssue]"], { name: "cls-lt" });
  // compositions
  line(s, sub.r, 2.55, fbk.x, 2.55, { begin: "diamond", color: K.navy, width: 1.1 });
  label(s, "1", sub.r + 0.05, 2.3, 0.3, { size: 10 }); label(s, "0..1", fbk.x - 0.45, 2.3, 0.42, { size: 10, align: "right" });
  line(s, fbk.cx, fbk.b, fbk.cx, ea.y, { begin: "diamond", color: K.navy, width: 1.1 });
  label(s, "1", fbk.cx + 0.07, fbk.b + 0.02, 0.3, { size: 10 }); label(s, "0..*", fbk.cx + 0.07, ea.y - 0.26, 0.5, { size: 10 });
  line(s, sub.cx, sub.b, sub.cx, sm.y, { begin: "diamond", color: K.navy, width: 1.1 });
  label(s, "1", sub.cx + 0.07, sub.b + 0.02, 0.3, { size: 10 }); label(s, "0..1", sub.cx + 0.07, sm.y - 0.26, 0.5, { size: 10 });
  // dependencies (dashed)
  line(s, 10.24, q.b, 10.24, wp.y, { dash: true, end: "arrow", color: K.g500 });
  line(s, 9.05, wp.b, 9.05, gw.y, { dash: true, end: "arrow", color: K.g500 });
  line(s, 11.54, wp.b, 11.54, lt.y, { dash: true, end: "arrow", color: K.g500 });
  line(s, wp.x, wp.y + 0.3, fbk.r, wp.y + 0.3, { dash: true, end: "arrow", color: K.g500 });
  label(s, "«create»", fbk.r + 0.0, wp.y + 0.05, 0.8, { size: 10, color: K.g500 });
  tb(s, "◆ composition (deleted together) · ⇢ dependency", { x: MX, y: 6.55, w: 6.5, h: 0.25, fontSize: 10, color: K.g500 });
}
s.addNotes(
  "SPEAKER: Muhammed Eren Bağ · 14:00–14:50\n\n" +
  "This class diagram shows the core of our product: submissions and AI feedback, exactly as in the code. A Submission is either a written text or a speaking recording. It owns at most one Feedback and, for speaking, one row of speech metrics — composition: if the submission is deleted, they go too. A Feedback owns any number of ErrorAnnotations; each one remembers whether it came from LanguageTool or from the language model.\n\n" +
  "On the right is the behaviour. Our entities are plain SQLAlchemy data classes; the logic lives in service modules — layered router, service, data. The queue gives the next job to the worker; the writing pipeline pre-checks the text, asks LanguageTool and the LLM gateway, merges the results and creates the Feedback. The gateway hides which provider answers — that is what made risk R1 manageable.\n\n" +
  "If asked 'why no methods on entities?': deliberate — data classes stay simple, logic is testable in the service modules."
);

// ======================================================================
// 16 · MUHAMMED — activity diagram UC-9 + AI quality
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC3 });
header(s, "IMPLEMENTATION · HONEST AI", "UC-9 Schreiben: rules first, then the model", "Muhammed Eren Bağ · 14:50");
{
  const act = (x, y, w, t, o = {}) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.55, rectRadius: 0.14, fill: { color: o.fill ?? K.white }, line: { color: o.line ?? K.tinte, width: 1 } });
    tb(s, t, { x: x + 0.05, y, w: w - 0.1, h: 0.55, fontSize: 11, color: o.color ?? K.navy, align: "center", valign: "middle", bold: !!o.bold });
    return { l: x, r: x + w, t: y, b: y + 0.55, cx: x + w / 2, cy: y + 0.275 };
  };
  const dec = (x, y) => {
    s.addShape(pres.shapes.DIAMOND, { x, y, w: 0.5, h: 0.5, fill: { color: K.marker }, line: { color: K.navy, width: 1 } });
    return { l: x, r: x + 0.5, t: y, b: y + 0.5, cx: x + 0.25, cy: y + 0.25 };
  };
  const endNode = (x, y) => {
    s.addShape(pres.shapes.OVAL, { x, y, w: 0.3, h: 0.3, fill: { color: K.white }, line: { color: K.navy, width: 1.25 } });
    s.addShape(pres.shapes.OVAL, { x: x + 0.07, y: y + 0.07, w: 0.16, h: 0.16, fill: { color: K.navy }, line: { type: "none" } });
    return { l: x, r: x + 0.3, cx: x + 0.15, cy: y + 0.15, t: y, b: y + 0.3 };
  };
  const C = { color: K.navy, width: 1 };
  const ar = (x1, y1, x2, y2) => line(s, x1, y1, x2, y2, { end: "triangle", color: K.navy, width: 1 });
  const seg = (x1, y1, x2, y2) => line(s, x1, y1, x2, y2, C);
  const DL = (t, x, y, w, al) => label(s, t, x, y, w, { size: 10, align: al ?? "left", color: K.navy, extra: { bold: true } });
  const GL = (t, x, y, w, al) => label(s, t, x, y, w, { size: 10, align: al ?? "left", color: K.g700 });
  const y1 = 2.3, y2 = 3.45, y3 = 4.55, y4 = 5.55;
  // row 1
  s.addShape(pres.shapes.OVAL, { x: MX, y: y1 + 0.125, w: 0.3, h: 0.3, fill: { color: K.navy }, line: { type: "none" } });
  const a1 = act(1.25, y1, 1.75, "Text schreiben, einreichen");
  ar(MX + 0.3, a1.cy, a1.l, a1.cy);
  const a2 = act(3.35, y1, 1.65, "Job in Warteschlange");
  ar(a1.r, a1.cy, a2.l, a2.cy);
  const d1 = dec(5.5, y1 + 0.025);
  DL("Vorprüfung ok?", d1.cx - 0.8, d1.t - 0.28, 1.6, "center");
  ar(a2.r, a2.cy, d1.l, d1.cy);
  const a3 = act(6.55, y1, 1.6, "LanguageTool prüft");
  ar(d1.r, d1.cy, a3.l, a3.cy); GL("[ja]", d1.r + 0.06, d1.cy - 0.27, 0.45);
  const a4 = act(8.5, y1, 1.75, "LLM bewertet (Anbieter n)");
  ar(a3.r, a3.cy, a4.l, a4.cy);
  // pre-check error
  const e1 = act(4.7, y2, 2.1, "Meldung: leer, zu kurz, kein Deutsch", { fill: K.papier100, line: K.korrektur, color: K.korrektur });
  ar(d1.cx, d1.b, d1.cx, e1.t); GL("[nein]", d1.cx + 0.06, d1.b + 0.0, 0.6);
  const en1 = endNode(4.1, e1.cy - 0.15); ar(e1.l, e1.cy, en1.r, en1.cy);
  // d2 under a4
  const d2 = dec(a4.cx - 0.25, y2 + 0.025);
  ar(a4.cx, a4.b, d2.cx, d2.t);
  DL("Antwort gültig?", d2.l - 1.55, d2.t - 0.27, 1.5, "right");
  // repair
  const rp = act(10.4, y2, 1.3, "1× reparieren");
  ar(d2.r, d2.cy, rp.l, rp.cy);
  GL("[JSON ungültig]", rp.l, rp.b + 0.03, rp.r - rp.l, "center");
  seg(rp.cx, rp.t, rp.cx, 3.2); ar(rp.cx, 3.2, d2.cx + 0.02, 3.2);
  // valid -> save
  const a5 = act(7.05, y2, 1.65, "Feedback speichern");
  ar(d2.l, d2.cy, a5.r, a5.cy); GL("[ja]", a5.r + 0.02, d2.cy + 0.02, 0.4);
  const a6 = act(6.95, y3, 1.85, "KI-Einschätzung anzeigen", { fill: K.navy, line: K.navy, color: K.white, bold: true });
  ar(a5.cx, a5.b, a5.cx, a6.t);
  const en2 = endNode(6.35, a6.cy - 0.15); ar(a6.l, a6.cy, en2.r, en2.cy);
  // 429 / timeout -> d3
  const d3 = dec(d2.l, y3);
  ar(d2.cx, d2.b, d3.cx, d3.t);
  GL("[429 / Timeout]", d2.cx - 1.38, d2.b + 0.06, 1.3, "right");
  DL("nächster Anbieter, < 60 s?", d3.r + 0.08, d3.t - 0.24, 2.2);
  // retry loop -> a4
  seg(d3.r, d3.cy, 11.9, d3.cy); seg(11.9, d3.cy, 11.9, a4.cy); ar(11.9, a4.cy, a4.r, a4.cy);
  GL("[ja]", d3.r + 0.08, d3.cy + 0.02, 0.4);
  // failure
  const e2 = act(d3.cx - 1.175, y4, 2.35, "failed: Text bleibt, „Erneut versuchen“", { fill: K.papier100, line: K.korrektur, color: K.korrektur });
  ar(d3.cx, d3.b, d3.cx, e2.t); GL("[nein]", d3.cx + 0.06, d3.b + 0.0, 0.6);
  const en3 = endNode(e2.r + 0.3, e2.cy - 0.15); ar(e2.r, e2.cy, en3.l, en3.cy);
  // stats
  const stats = [["12 / 12", "calibration texts within ±1 band"], ["20 / 20", "runs under 60 s · median 18 s"]];
  stats.forEach(([n2, l], i) => {
    const x = MX + i * 2.35, y = 5.85;
    card(s, x, y, 2.2, 0.85, { fill: K.tinte50, line: null, name: `ai-stat-${i}` });
    tb(s, [{ text: n2, options: { fontFace: HEAD, fontSize: 18, bold: true, color: K.tinte, breakLine: true } }, { text: l, options: { fontSize: 10.5, color: K.g700 } }], { x: x + 0.15, y, w: 2.0, h: 0.85, valign: "middle" });
  });
}
s.addNotes(
  "SPEAKER: Muhammed Eren Bağ · 14:50–15:50\n\n" +
  "This is the activity diagram of use case 9, writing with AI feedback, including the alternative and error paths. The learner submits a text; it goes into the job queue. First a pre-check: if the text is empty, too short or not German, the learner gets a clear message — no AI call is wasted. Otherwise LanguageTool marks the rule-based errors, which are real errors the AI cannot invent. Then a free language model scores the text against the TestDaF criteria.\n\n" +
  "If the answer is not valid JSON, the gateway repairs it once. If a provider says 'too many requests' or times out, the next provider takes over — as long as we are under 60 seconds. If all fail, the submission is marked failed, the text is kept and the learner can try again. Otherwise the feedback is stored and shown — always labelled 'KI-Einschätzung'.\n\n" +
  "Does it work? 12 of 12 calibration texts were scored within one band of the expected result, and 20 of 20 timed runs finished under 60 seconds, median 18 seconds. Let me show you."
);

demoSlide({
  section: SEC3,
  title: "AI feedback on a real writing task",
  minutes: "1 MIN",
  speaker: "Muhammed Eren Bağ · Schreiben feedback (built by Muhammed)",
  account: "Deniz · demo.fortgeschritten@example.de",
  steps: [
    ["Üben → Schreiben", "„Lehrveranstaltungen im Netz“: chart, editor, word count"],
    ["„Demo-Text einfügen“ → submit", "Status while the AI works: „KI denkt nach …“"],
    ["KI-Einschätzung", "Marked errors, criteria scores, Redemittel"],
  ],
  watch: "Grammar errors come from LanguageTool rules first — and every score carries the label “KI-Einschätzung”.",
  notes:
    "SPEAKER: Muhammed Eren Bağ · 15:50–17:00 (live demo, browser profile: Deniz)\n\n" +
    "1. Üben → Schreiben → 'Lehrveranstaltungen im Netz' (sch2-0002): show the chart and the word counter.\n" +
    "2. Click 'Demo-Text einfügen', then submit.\n" +
    "3. Show the feedback: marked errors, criteria, Redemittel, the KI-Einschätzung label.\n\n" +
    "Then: 'So far, a learner alone. Now a classroom — this part was built by Yiğithan.' Switch to the Frau Weber browser profile, then back to the slides.",
});

// ======================================================================
// 18 · MUHAMMED — classroom (Yiğithan) + class diagram 2
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC3 });
header(s, "IMPLEMENTATION · IN THE CLASSROOM", "The teacher role you asked for in Milestone 1", "Muhammed Eren Bağ · 17:00");
{
  // class diagram (left)
  const u = classBox(s, MX, 1.95, 2.55, "User", "entity", ["+email: str", "+role: Role", "+level: str [0..1]", "+failed_logins: int"], [], { name: "cls-user" });
  const role = classBox(s, MX, 4.55, 2.55, "Role", "enumeration", ["LERNENDE", "LEHRKRAFT", "ADMIN"], [], { name: "cls-role" });
  const kl = classBox(s, 3.95, 1.95, 2.45, "SchoolClass", "entity", ["+name: str", "+join_code: str  {6 chars}"], [], { name: "cls-class" });
  const cm = classBox(s, 3.95, 3.75, 2.45, "ClassMember", "entity", ["+joined_at: datetime"], [], { name: "cls-member" });
  const as = classBox(s, 3.95, 5.12, 2.45, "Assignment", "entity", ["+title: str", "+mode: str  {practice | exam}", "+due_at: datetime [0..1]"], [], { name: "cls-assignment" });
  // relations
  line(s, u.r, 2.45, kl.x, 2.45, { color: K.navy, width: 1 }); label(s, "1", u.r + 0.04, 2.2, 0.3, { size: 10 }); label(s, "0..*", kl.x - 0.48, 2.2, 0.45, { size: 10, align: "right" }); label(s, "teacher", u.r + 0.03, 2.47, 0.65, { size: 10, color: K.g500 });
  line(s, kl.cx, kl.b, kl.cx, cm.y, { begin: "diamond", color: K.navy, width: 1 }); label(s, "0..*", kl.cx + 0.07, cm.y - 0.26, 0.5, { size: 10 });
  line(s, u.r, 3.3, cm.x, 4.1, { color: K.navy, width: 1 }); label(s, "1", u.r + 0.04, 3.05, 0.3, { size: 10 }); label(s, "0..*", cm.x - 0.48, 4.12, 0.45, { size: 10, align: "right" }); label(s, "learner", u.r + 0.02, 3.62, 0.65, { size: 10, color: K.g500 });
  line(s, kl.r, 2.75, kl.r + 0.25, 2.75, { color: K.navy, width: 1 }); line(s, kl.r + 0.25, 2.75, kl.r + 0.25, as.y + 0.35, { color: K.navy, width: 1 });
  line(s, kl.r + 0.25, as.y + 0.35, as.r, as.y + 0.35, { color: K.navy, width: 1, begin: "none" });
  label(s, "1", kl.r + 0.02, 2.5, 0.25, { size: 10 }); label(s, "0..*", kl.r + 0.0, as.y + 0.38, 0.5, { size: 10 });
  line(s, u.cx, u.b, u.cx, role.y, { color: K.navy, width: 1, end: "arrow" });
  // features (right)
  const x2 = 6.85, w2 = W - MX - x2;
  const feats = [
    ["Classes & homework", "Join with a code (e.g. B2KURS); assign any task or simulation with a deadline; one results table per class.", "users", K.tinte],
    ["Präsentieren", "Any task full-screen on the board, step by step; the solution on one key.", "presentation", K.schreiben],
    ["Live-Quiz", "6-digit PIN, students' phones over WebSocket, points for accuracy and speed; tested with 30 clients under 300 ms.", "phone", K.sprechen],
  ];
  feats.forEach(([t, d, icon, c], i) => {
    const y = 1.95 + i * 1.42;
    card(s, x2, y, w2, 1.28, { name: `class-feat-${i}` });
    iconCircle(s, x2 + 0.22, y + 0.22, 0.55, c, icon);
    tb(s, t, { x: x2 + 0.95, y: y + 0.15, w: w2 - 1.15, h: 0.36, fontFace: HEAD, fontSize: 16, bold: true });
    tb(s, d, { x: x2 + 0.95, y: y + 0.52, w: w2 - 1.15, h: 0.72, fontSize: 12, color: K.g700 });
  });
  tb(s, [
    { text: "Built by ", options: { color: K.g500 } },
    { text: "Yiğithan Doğru", options: { bold: true, color: K.graphit } },
    { text: " (teacher module, live quiz) and ", options: { color: K.g500 } },
    { text: "Ali Eren Yaşa", options: { bold: true, color: K.graphit } },
    { text: " (presentation mode)", options: { color: K.g500 } },
  ], { x: x2, y: 6.3, w: w2, h: 0.45, fontSize: 12, valign: "middle" });
}
s.addNotes(
  "SPEAKER: Muhammed Eren Bağ · 17:00–17:50\n\n" +
  "In Milestone 1 you asked whether we need a teacher role. We built it. This part was made by Yiğithan, who is ill today, with Ali's presentation mode — so I present it for them.\n\n" +
  "On the left is the second class diagram: every User has a Role — learner, teacher or admin. A teacher owns any number of classes; a class has members and assignments; a learner can be a member of many classes.\n\n" +
  "On the right, what Frau Weber can do: students join with a class code, she assigns homework and sees all results in one table; she can put any task on the board; and the live quiz runs on students' phones — tested with 30 simultaneous clients under 300 milliseconds."
);

demoSlide({
  section: SEC3,
  title: "Frau Weber's lesson",
  minutes: "1.2 MIN",
  speaker: "Muhammed Eren Bağ · for Yiğithan Doğru",
  account: "Frau Weber · demo.lehrkraft@example.de",
  steps: [
    ["Meine Klassen → „TestDaF-Kurs B2“", "9 learners, 5 homework assignments, results table"],
    ["Präsentieren", "Full screen (F), next (→), solution (L)"],
    ["Live-Quiz „Wortschatz B2“", "„Live starten“: phones join with the PIN, leaderboard"],
  ],
  watch: "The same task works as practice, homework, on the board and as a live quiz.",
  notes:
    "SPEAKER: Muhammed Eren Bağ · 17:50–19:00 (live demo, browser profile: Frau Weber)\n\n" +
    "Go straight to 'Meine Klassen' (the teacher's /dashboard shows a student text — known issue, skip it).\n" +
    "1. Meine Klassen → TestDaF-Kurs B2: learners, homework; open one homework → results table.\n" +
    "2. Präsentieren a task: F full screen, → next, L solution. Esc to leave.\n" +
    "3. Live-Quiz 'Wortschatz B2' → Live starten → PIN. Emir, Mert and Kayra join on their phones (laptop IP, same Wi-Fi). Two questions, leaderboard.\n\n" +
    "HANDOVER → Ali: 'Back to Deniz — her exam is coming. Ali.' Switch to the Deniz profile.",
});

// ======================================================================
// 20 · ALI — Lesen, simulation, paper
// ======================================================================
const SEC4 = "4 · Results (Ali, Kayra)";
pres.addSection({ title: SEC4 });
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC4 });
header(s, "RESULTS · PRACTISE LIKE THE REAL EXAM", "Exam-true practice — digital and paper-based", "Ali Eren Yaşa · 19:00");
{
  const items = [
    ["Lesen practice", "21 Lesen tasks (LES-1 … 7, B1–C1). Answer → solution, explanation and one of 17 strategy cards.", "lesen", K.lesen],
    ["Exam simulation", "Real timing per task, no going back. Result: an estimated score out of 20, the TDN band and the weakest task types.", "timer", K.tinte],
    ["Paper-based TestDaF", "Choose your version in the profile. Section timer, free navigation inside a section, time to transfer answers.", "filetext", K.g700],
  ];
  items.forEach(([h, d, icon, c], i) => {
    const y = 1.95 + i * 1.6;
    card(s, MX, y, 6.35, 1.42, { name: `ali-${i}` });
    iconCircle(s, MX + 0.3, y + 0.32, 0.72, c, icon);
    tb(s, h, { x: MX + 1.3, y: y + 0.2, w: 4.85, h: 0.38, fontFace: HEAD, fontSize: 18, bold: true });
    tb(s, d, { x: MX + 1.3, y: y + 0.6, w: 4.85, h: 0.75, fontSize: 13.5, color: K.g700 });
  });
  const x2 = MX + 6.65, w2 = CW - 6.65;
  card(s, x2, 1.95, w2, 4.62, { name: "sim-chart" });
  tb(s, "Deniz's two Lesen simulations", { x: x2 + 0.35, y: 2.2, w: w2 - 0.7, h: 0.4, fontFace: HEAD, fontSize: 18, bold: true });
  tb(s, "Correct answers out of 35", { x: x2 + 0.35, y: 2.6, w: w2 - 0.7, h: 0.3, fontSize: 12, color: K.g500 });
  s.addChart(pres.charts.BAR, [{ name: "Correct of 35", labels: ["Simulation 1", "Simulation 2"], values: [12, 22] }], {
    x: x2 + 0.3, y: 3.0, w: w2 - 0.6, h: 3.05,
    barDir: "col", barGapWidthPct: 70, chartColors: [K.tinte],
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: K.graphit, dataLabelFontSize: 16, dataLabelFontBold: true, dataLabelFontFace: "+mn-lt",
    catAxisLabelColor: K.g700, catAxisLabelFontSize: 13, catAxisLabelFontFace: "+mn-lt",
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 35,
    valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisLineShow: false,
    showLegend: false, showTitle: false,
  });
  tb(s, "Demo data · each result also shows the TDN band per task type", { x: x2 + 0.35, y: 6.1, w: w2 - 0.7, h: 0.3, fontSize: 11, italic: true, color: K.g500 });
}
s.addNotes(
  "SPEAKER: Ali Eren Yaşa · 19:00–20:00\n\n" +
  "Thanks, Muhammed. Deniz's exam is coming, so she needs practice that feels real. I wrote the Lesen content: 21 tasks across all seven Lesen task types. After answering you see the solution, an explanation and a strategy card.\n\n" +
  "In the exam simulation the rules are strict: each task has its own timer, the server keeps the time and you cannot go back. At the end you get an estimated score out of 20, the TDN band and your weakest task types. On the right: Deniz's two simulations, from 12 to 22 correct answers out of 35.\n\n" +
  "Many learners take the paper-based TestDaF, which has different rules — I built that version: one timer per section, free navigation inside a section and time to transfer answers."
);

demoSlide({
  section: SEC4,
  title: "From practice to a score",
  minutes: "2.5 MIN",
  speaker: "Ali Eren Yaşa · Lesen, paper TestDaF (built by Ali)",
  account: "Deniz · demo.fortgeschritten@example.de",
  steps: [
    ["Üben → Lesen → LES-3", "Answer, see solution + explanation, open „Strategie“"],
    ["Fortschritt → „Lesen – Simulation 1“", "0–20 score, TDN band, result per task type"],
    ["Back to Fortschritt", "Chart over time, weakest task types, 12 → 22"],
    ["Paper-based version", "Profil → TestDaF version → paper catalogue"],
  ],
  watch: "The score is an estimate — and it always points to what Deniz should practise next.",
  notes:
    "SPEAKER: Ali Eren Yaşa · 20:00–22:30 (live demo, browser profile: Deniz)\n\n" +
    "1. Üben → Lesen → LES-3: answer one question, submit, show solution, explanation and the Strategie card.\n" +
    "2. Fortschritt → Simulationen → 'Lesen – Simulation 1': x/20, TDN band, per-task-type table. Do NOT start a new simulation — it would change Deniz's data.\n" +
    "3. Back to Fortschritt: chart over time, weakest task types, the improvement.\n" +
    "4. Profil → TestDaF version → paper-based catalogue (switch back afterwards).\n\n" +
    "HANDOVER → Kayra: 'On exam day you also have to listen — and speak to a computer. Kayra.'",
});

// ======================================================================
// 22 · KAYRA — Hören + Sprechen
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC4 });
header(s, "RESULTS · LISTEN AND SPEAK", "Hören like on exam day, Sprechen with feedback", "Kayra Görgeç · 22:30");
{
  const y = 1.95, h = 4.7, w = (CW - 0.3) / 2;
  card(s, MX, y, w, h, { name: "hoeren" });
  iconCircle(s, MX + 0.35, y + 0.3, 0.66, K.hoeren, "hoeren");
  tb(s, "Hören", { x: MX + 1.2, y: y + 0.32, w: w - 1.5, h: 0.45, fontFace: HEAD, fontSize: 22, bold: true, color: K.hoeren });
  tb(s, "12 listening tasks · HOE-1, 4, 6, 7", { x: MX + 1.2, y: y + 0.78, w: w - 1.5, h: 0.3, fontSize: 13, color: K.g500 });
  tb(s, bullets([
    "Exam mode: listen only once, no pause, no rewind — like the real test",
    "Reading time before the audio starts",
    "Original dialogues and lectures; audio generated with Piper, an open-source voice",
    "After submitting: the transcript with the answers highlighted",
  ], { gap: 10 }), { x: MX + 0.35, y: y + 1.45, w: w - 0.7, h: 3.0, fontSize: 15, color: K.g700 });
  const x2 = MX + w + 0.3;
  card(s, x2, y, w, h, { name: "sprechen" });
  iconCircle(s, x2 + 0.35, y + 0.3, 0.66, K.sprechen, "sprechen");
  tb(s, "Sprechen", { x: x2 + 1.2, y: y + 0.32, w: w - 1.5, h: 0.45, fontFace: HEAD, fontSize: 22, bold: true, color: K.sprechen });
  tb(s, "9 speaking tasks · SPR-1 … 3 · B1–C1", { x: x2 + 1.2, y: y + 0.78, w: w - 1.5, h: 0.3, fontSize: 13, color: K.g500 });
  const nodes = [["Recording", K.sprechen], ["Whisper", K.g700], ["Metrics + rubric", K.tinte], ["KI-Einschätzung", K.navy]];
  const nw = 1.13, ng = 0.22, nx0 = x2 + 0.35;
  nodes.forEach(([t, c], i) => {
    const nx = nx0 + i * (nw + ng);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: nx, y: y + 1.35, w: nw, h: 0.62, rectRadius: 0.1, fill: { color: c }, line: { type: "none" } });
    tb(s, t, { x: nx + 0.04, y: y + 1.35, w: nw - 0.08, h: 0.62, fontSize: 11, bold: true, color: K.white, align: "center", valign: "middle" });
    if (i < nodes.length - 1) s.addImage({ path: A("ic-arrow.png"), x: nx + nw + 0.02, y: y + 1.56, w: 0.18, h: 0.18 });
  });
  tb(s, bullets([
    "Exam flow: situation → preparation countdown → beep → automatic recording",
    "Feedback: transcript with long pauses, words per minute, rubric, better phrasings",
    "Recordings are deleted right after transcription",
  ], { gap: 10 }), { x: x2 + 0.35, y: y + 2.25, w: w - 0.7, h: 2.3, fontSize: 15, color: K.g700 });
}
s.addNotes(
  "SPEAKER: Kayra Görgeç · 22:30–23:15\n\n" +
  "Thanks, Ali. I wrote the Hören and Sprechen content and tested the speaking flow. In the real TestDaF you often hear a recording only once, so our player has no pause and no rewind in exam mode, with reading time first. All dialogues and lectures are ours; the audio comes from Piper, an open-source voice.\n\n" +
  "Sprechen copies the digital exam: situation, preparation countdown, beep, automatic recording. Whisper turns the recording into text; we measure fluency — words per minute, long pauses — and the AI scores it with a rubric. The recording is deleted right after transcription."
);

demoSlide({
  section: SEC4,
  title: "Exam-day listening and speaking",
  minutes: "1.8 MIN",
  speaker: "Kayra Görgeç · Hören & Sprechen content (Kayra)",
  account: "Deniz · demo.fortgeschritten@example.de",
  steps: [
    ["Hören → HOE-6 → „Im Prüfungsmodus bearbeiten“", "Reading time, then one play only (sound on!)"],
    ["Üben → Sprechen → „Bachelorarbeit: Firma oder Uni?“", "Countdown, beep, „Demo-Aufnahme senden“"],
    ["Feedback", "Transcript, pauses, words per minute, rubric"],
  ],
  watch: "Fluency is measured, not guessed: words per minute, long pauses, fillers — all labelled “KI-Einschätzung”.",
  notes:
    "SPEAKER: Kayra Görgeç · 23:15–25:00 (live demo, browser profile: Deniz)\n\n" +
    "1. Üben → Hören → HOE-6 'Ein Garten auf dem Campus' → 'Im Prüfungsmodus bearbeiten': reading time runs, then the audio plays once; ~10 seconds is enough. Check the projector sound before the presentation!\n" +
    "2. Sprechen → 'Bachelorarbeit: Firma oder Uni?' (spr2-0002): situation and countdown; then 'Demo-Aufnahme senden' (safe, cached).\n" +
    "3. Feedback: transcript with pauses, metrics, rubric, the 'KI-Einschätzung' label.\n\n" +
    "Then: 'How do we know all of this works? We tested it.' Back to the slides.",
});

// ======================================================================
// 24 · KAYRA — QA overview
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC4 });
header(s, "QUALITY ASSURANCE", "Tested on four levels — automatically on every push", "Kayra Görgeç · 25:00");
{
  // pyramid (left)
  const lv = [
    ["Acceptance", "Rehearsals with the demo script", K.navy, 2.2],
    ["System tests", "Test day 17.12: everyone tests another person's feature · browser matrix", K.tinte800, 3.3],
    ["Integration tests", "API + PostgreSQL via TestClient, worker, WebSocket", K.tinte, 4.4],
    ["Unit / component tests", "Scoring, Leitner, placement rules, gateway, parsers", K.tinte400, 5.5],
  ];
  const cx = MX + 2.9, y0 = 1.95, lh = 1.08;
  lv.forEach(([t, d, c, w], i) => {
    const y = y0 + i * (lh + 0.08);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx - w / 2, y, w, h: lh, rectRadius: 0.1, fill: { color: c }, line: { type: "none" }, objectName: `pyr-${i}` });
    tb(s, [{ text: t, options: { bold: true, fontSize: 13.5, breakLine: true } }, { text: d, options: { fontSize: 10.5 } }], { x: cx - w / 2 + 0.12, y, w: w - 0.24, h: lh, color: K.white, align: "center", valign: "middle" });
  });
  // numbers (right)
  const x2 = 6.85, w2 = W - MX - x2;
  const nums = [
    ["583", "API tests passed in CI (17.12) · 18 skipped: need ffmpeg"],
    ["105", "web unit tests passed · plus Playwright E2E flows"],
    ["20 / 20", "AI feedback runs under 60 s (NFA-01)"],
    ["30", "live-quiz clients at once, latency under 300 ms"],
  ];
  const nw2 = (w2 - 0.3) / 2, nh = 1.45;
  nums.forEach(([n2, l], i) => {
    const nx = x2 + (i % 2) * (nw2 + 0.3), ny = 1.95 + Math.floor(i / 2) * (nh + 0.25);
    card(s, nx, ny, nw2, nh, { name: `qa-num-${i}` });
    tb(s, n2, { x: nx + 0.22, y: ny + 0.12, w: nw2 - 0.4, h: 0.62, fontFace: HEAD, fontSize: 30, bold: true, color: K.tinte, valign: "middle" });
    tb(s, l, { x: nx + 0.22, y: ny + 0.76, w: nw2 - 0.4, h: 0.62, fontSize: 11.5, color: K.g700 });
  });
  card(s, x2, 5.4, w2, 1.27, { fill: K.tinte50, line: null, name: "ci" });
  iconCircle(s, x2 + 0.22, 5.62, 0.55, K.tinte, "gitbranch");
  tb(s, [
    { text: "CI on every push: ", options: { bold: true, color: K.tinte } },
    { text: "content check of all files, ruff, pytest · lint, type check, unit tests, production build. Red CI = no merge." },
  ], { x: x2 + 0.95, y: 5.4, w: w2 - 1.15, h: 1.27, fontSize: 12.5, valign: "middle" });
}
s.addNotes(
  "SPEAKER: Kayra Görgeç · 25:00–25:45\n\n" +
  "We tested on four levels, like in the lecture. At the bottom, unit tests for the logic: scoring, Leitner boxes, the placement rules, the AI gateway. Integration tests run the real API against a PostgreSQL database. System tests: yesterday was our test day — everyone tested a feature built by someone else, plus a browser matrix: Chrome, Edge and Firefox fully, Safari for recording. And the demo rehearsals are our acceptance test.\n\n" +
  "In yesterday's CI run 583 API tests passed; 18 were skipped because they need ffmpeg, and we run those locally. 105 web tests passed. Every push runs the whole pipeline, and nothing with a red CI is merged."
);

// ======================================================================
// 25 · KAYRA — test cases
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC4 });
header(s, "QUALITY ASSURANCE · TEST CASES", "One test case per use case — focus on errors and limits", "Kayra Görgeç · 25:45");
{
  const sz = 11;
  const P = stCell("pass", sz);
  const rows = [
    ["TC-01", "UC-1", "5 wrong passwords in a row", "Account locked for 5 min (HTTP 423)", "423; login works again after 5 min", P],
    ["TC-02", "UC-2", "Learner answers every block wrong, starting at A2", "Test ends at A1, no endless loop", "Result A1 after the minimum blocks", P],
    ["TC-04", "UC-4", "Time of a simulation task runs out", "Draft saved, next task opens, no way back", "Task closed with draft, next task shown", P],
    ["TC-07", "UC-7", "Learner enters an invalid class code", "Clear error, no membership created", "Error message, member list unchanged", P],
    ["TC-08", "UC-8", "Phone joins with a wrong quiz PIN", "Message, no join", "„Zu dieser PIN läuft kein Quiz …“ (test day)", P],
    ["TC-09", "UC-9", "AI provider answers 429 / all providers down", "Next provider; if all fail: text kept, retry", "Switches provider; text kept, retry works", P],
    ["TC-10", "UC-10", "Upload of a file that is not audio", "Rejected with HTTP 422, nothing stored", "422 AUDIO_INVALID, no file left", P],
    ["TC-13", "UC-13", "30 phones answer at the same time", "Every client gets results < 300 ms", "All 30 clients under 300 ms", P],
  ];
  table(s, ["TC", "UC", "Input / steps", "Expected result", "Actual result", "Status"], rows, { x: MX, y: 1.95, w: CW, colW: [0.72, 0.72, 3.0, 3.0, 3.35, 1.14], size: sz, rowH: 0.47, name: "tc-table" });
  tb(s, "Precondition for all: Docker stack running, test database seeded. Automated tests ran in CI on 17.12; TC-08 by hand on the test day. All 13 test cases with preconditions and steps: documentation, chapter 9.", { x: MX, y: 6.3, w: CW, h: 0.45, fontSize: 11, italic: true, color: K.g500 });
}
s.addNotes(
  "SPEAKER: Kayra Görgeç · 25:45–26:30\n\n" +
  "For every use case we have at least one test case with precondition, input, expected and actual result. Here are eight of the thirteen; we picked the ones that test errors and limits. For example: five wrong passwords lock the account for five minutes. If the AI provider says 'too many requests', the next one takes over, and if all fail, the text is not lost. A file that is not audio is rejected. And 30 phones in the live quiz still get their results in under 300 milliseconds.\n\n" +
  "All eight passed: seven automatically in CI, one by hand on the test day. Eren, over to you for the results.\n\n" +
  "Test names (for questions): test_lock_after_five_failures_423 · test_weak_learner_goes_down_to_a1 · test_timeout_closes_task_with_draft_and_advances · test_invalid_code · test day erenbag (wrong PIN) · test_429_switches_to_next_provider_after_backoff + test_failed_job_keeps_text_and_retry_works · test_upload_rejects_bad_input · test_load_30_clients_latency_under_300ms."
);

// ======================================================================
// 26 · EREN — requirements status
// ======================================================================
const SEC5 = "5 · Results & conclusion (Eren)";
pres.addSection({ title: SEC5 });
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC5 });
header(s, "RESULTS · REQUIREMENTS", "10 of 18 fully met, 7 partly, 1 not yet", "Eren Şimşek · 26:30");
{
  const sz = 10.5;
  const D = () => stCell("done", sz), Pp = () => stCell("part", sz), Nn = () => stCell("none", sz);
  const fa = [
    ["FA-01", "Register & log in, lockout", D(), "TC-01, 12 tests"],
    ["FA-02", "Task catalogue & filters", D(), "German only (scope)"],
    ["FA-03", "Writing with AI feedback", D(), "Calibration 12/12"],
    ["FA-04", "Speaking with AI feedback", D(), "TC-10, browser matrix"],
    ["FA-05", "Reading & listening, auto-scored", D(), "18 scoring tests"],
    ["FA-06", "Progress dashboard", D(), "6 tests, demo"],
    ["FA-07", "Delete account & data", Nn(), "postponed"],
    ["FA-08", "Exam simulation, digital/paper", D(), "TC-04, demo"],
    ["FA-09", "Placement test", Pp(), "calibration open"],
    ["FA-10", "Flashcards (Leitner)", Pp(), "showcase version"],
    ["FA-11", "Teacher: classes, homework", D(), "TC-07, test day 4/4"],
    ["FA-12", "Live quiz & presentation mode", D(), "TC-08, TC-13"],
  ];
  const nfa = [
    ["NFA-01", "Response time", Pp(), "median 18 s; ≤ 60 s: 20/20"],
    ["NFA-02", "Security, privacy", Pp(), "no HTTPS in demo"],
    ["NFA-03", "Usability", Pp(), "team tests only"],
    ["NFA-04", "Browsers", Pp(), "Safari partly"],
    ["NFA-05", "Fault tolerance", D(), "TC-09, offline test"],
    ["NFA-06", "Maintainability", Pp(), "coverage not measured"],
  ];
  table(s, ["Nr.", "Requirement", "Status", "Evidence"], fa, { x: MX, y: 1.9, w: 7.3, colW: [0.72, 2.9, 1.48, 2.2], size: sz, rowH: 0.33, name: "fa-table" });
  table(s, ["Nr.", "Requirement", "Status", "Evidence"], nfa, { x: 8.25, y: 1.9, w: W - MX - 8.25, colW: [0.8, 1.25, 1.0, 1.33], size: sz, rowH: 0.5, name: "nfa-table" });
  card(s, 8.25, 5.4, W - MX - 8.25, 1.35, { fill: K.tinte50, line: null, name: "why-not" });
  tb(s, [
    { text: "Why not (yet)? ", options: { bold: true, color: K.tinte } },
    { text: "FA-07: teacher role first (your MS1 feedback). FA-09/10: showcase versions. NFA-01: the MS2 goal of 20 s holds only at the median.", options: { color: K.g700 } },
  ], { x: 8.4, y: 5.4, w: W - MX - 8.55, h: 1.35, fontSize: 11, valign: "middle" });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 26:30–27:40\n\n" +
  "Thank you, Kayra. Here is every requirement with its status and evidence. Of 18 requirements, 10 are fully met and backed by a test case or a measurement. Seven are partly met: the placement test still needs a calibration with real learners; the flashcards are a showcase version; usability and Safari we have only tested inside the team; the demo runs without HTTPS; we do not measure test coverage yet; and the MS2 response-time goal of 20 seconds holds only for the median — 18 seconds — while all 20 of 20 runs stay under 60.\n\n" +
  "One is not met: deleting your account, FA-07. When time got short we chose to build the teacher role you asked for in Milestone 1 first. It is the first item for the next phase.\n\n" +
  "Note: NFA-01 in MS2 was ≤ 20 s for ≥ 90 % of 20 requests; measured: median 18 s, p90 35 s, max 45 s — so honest status is \u2018teilweise\u2019."
);

// ======================================================================
// 27 · EREN — individual performance (Teil C)
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC5 });
header(s, "INDIVIDUAL PERFORMANCE", "560 PePo for seven people — agreed as a team", "Eren Şimşek · 27:40");
{
  const sz = 11;
  const ppl = [
    ["Eren Şimşek", "Project lead, architecture, backend, simulation, reviews & merges", 84, 17],
    ["Emir Tuna Yar", "Scrum Master, grammar content, placement test, explanations", 8, 2],
    ["Mert Oğuz Mirzaoğlu", "Vocabulary content, flashcards, daily plan", 11, 2],
    ["Muhammed Eren Bağ", "AI gateway, Schreiben pipeline, calibration, demo preparation", 31, 13],
    ["Ali Eren Yaşa", "Lesen & Schreiben content, paper TestDaF, presentation mode", 8, 3],
    ["Kayra Görgeç", "Hören & Sprechen content, speaking tests, browser tests", 8, 3],
    ["Yiğithan Doğru", "Teacher module, live quiz, demo data, audio player & Piper TTS", 24, 6],
  ];
  const rows = ppl.map(([n2, t, c, p]) => [{ text: n2, options: { bold: true } }, t, { text: String(c), options: { align: "center" } }, { text: String(p), options: { align: "center" } }, { text: "80", options: { align: "center", bold: true } }, { text: "80 / 100 × 20 = 16", options: { align: "center" } }]);
  rows.push([{ text: "Sum", options: { bold: true } }, "", "", "", { text: "560", options: { align: "center", bold: true } }, ""]);
  table(s, ["Name", "Tasks in the project", "Commits*", "PRs*", "PePo", "Performance"], rows, { x: MX, y: 1.9, w: CW, colW: [2.15, 5.2, 0.95, 0.75, 0.75, 2.13], size: sz, rowH: 0.42, name: "pepo-table" });
  tb(s, "* on main, 17.12. The content team wrote much of its work in shared documents that the code team converted, so commits under-count content work. Every member gets 80 PePo, so no deviation needs a reason.", { x: MX, y: 5.95, w: CW, h: 0.6, fontSize: 11, italic: true, color: K.g500 });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 27:40–28:20\n\n" +
  "As requested, here is our individual performance table. We have 560 performance points for seven people. As a team we decided on 80 for everyone: each of us carried a work stream that the product needs. The commit numbers look uneven because the content team wrote most of their material in shared documents, which the code team then converted into the repository.\n\n" +
  "BEFORE PRESENTING: the team must confirm the PePo distribution. If it changes, every value ≠ 80 needs a 1–2 sentence reason (Teil C)."
);

// ======================================================================
// 28 · EREN — conclusion & outlook
// ======================================================================
s = pres.addSlide({ masterName: "LIGHT", sectionTitle: SEC5 });
header(s, "CONCLUSION & OUTLOOK", "What we learned — and where Fluencify goes next", "Eren Şimşek · 28:20");
{
  const quad = [
    ["What worked", "thumbsup", K.lesen, ["Own branch + PR + CI kept main stable", "Phase files with acceptance criteria", "Rules-first AI with honest labels"]],
    ["What didn't", "alert", K.korrektur, ["The build started late → a December crunch", "Sprint backlogs not kept after Sprint 4", "Account deletion postponed"]],
    ["Problems → solutions", "wrench", K.schreiben, ["Free-tier limits → gateway chain, cache", "Merge conflicts → folder rules", "Safari audio → ffmpeg conversion"]],
    ["What we are proud of", "award", K.tinte, ["Both TestDaF formats, exam-true", "A teacher module with a live quiz", "Everything runs for €0"]],
  ];
  const qw = (7.6 - 0.25) / 2, qh = 2.25;
  quad.forEach(([t, icon, c, items], i) => {
    const x = MX + (i % 2) * (qw + 0.25), y = 1.95 + Math.floor(i / 2) * (qh + 0.22);
    card(s, x, y, qw, qh, { name: `concl-${i}` });
    iconCircle(s, x + 0.2, y + 0.18, 0.5, c, icon);
    tb(s, t, { x: x + 0.82, y: y + 0.18, w: qw - 1.0, h: 0.5, fontFace: HEAD, fontSize: 15, bold: true, valign: "middle" });
    tb(s, bullets(items, { gap: 5 }), { x: x + 0.2, y: y + 0.8, w: qw - 0.35, h: qh - 0.9, fontSize: 12, color: K.g700 });
  });
  const x2 = MX + 7.9, w2 = W - MX - x2;
  card(s, x2, 1.95, w2, 4.72, { fill: K.tinte, line: null, name: "outlook" });
  tb(s, "NEXT", { x: x2 + 0.3, y: 2.15, w: w2 - 0.6, h: 0.28, fontSize: 11, bold: true, color: K.marker, charSpacing: 2 });
  tb(s, "Outlook", { x: x2 + 0.3, y: 2.45, w: w2 - 0.6, h: 0.5, fontFace: HEAD, fontSize: 22, bold: true, color: K.white });
  tb(s, bullets([
    "Account deletion and HTTPS deployment",
    "All 23 TestDaF task types, full mock exams",
    "A complete A1 → C1 path and an adaptive study plan",
    "Teachers create tasks; a school pilot",
    "Teacher corrections improve the AI calibration",
  ], { gap: 8 }), { x: x2 + 0.3, y: 3.1, w: w2 - 0.55, h: 3.4, fontSize: 13.5, color: K.white });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 28:20–29:40\n\n" +
  "Our conclusion. What worked: the rule that everyone works on their own branch and nothing reaches main without review and green tests kept our product stable with seven people. Small phases with acceptance criteria let us work in parallel. And putting rules before AI made the feedback trustworthy.\n\n" +
  "What didn't: we started building too late, which meant a crunch in December. We stopped updating the sprint backlogs after Sprint 4 and tracked everything in phase files instead. And account deletion is still missing.\n\n" +
  "We are proud that Fluencify covers both TestDaF formats, has a real teacher module with a live quiz — and costs nothing to run.\n\n" +
  "Next: account deletion and a proper HTTPS deployment, then all 23 TestDaF task types, the full A1-to-C1 path with an adaptive study plan, and a pilot in a real school, where teacher corrections make the AI better."
);

// ======================================================================
// 29 · CLOSING
// ======================================================================
s = pres.addSlide({ masterName: "DARK", sectionTitle: SEC5 });
tb(s, "Danke!", { x: MX, y: 1.3, w: 6.8, h: 1.6, fontFace: HEAD, fontSize: 96, bold: true, color: K.white, valign: "middle" });
tb(s, "Questions?", { x: MX + 0.05, y: 2.95, w: 6.5, h: 0.8, fontFace: HEAD, fontSize: 36, bold: true, color: K.marker, valign: "middle" });
tb(s, "Find your voice — and your level, your plan and your score.", { x: MX + 0.05, y: 3.9, w: 6.2, h: 0.8, fontSize: 17, color: K.tinte100 });
s.addImage({ path: A("mark-white.png"), x: 7.55, y: 1.45, w: 5.0, h: 5.0 / 1.5333 });
{
  const names = ["Eren Şimşek", "Emir Tuna Yar", "Mert Oğuz Mirzaoğlu", "Muhammed Eren Bağ", "Ali Eren Yaşa", "Kayra Görgeç", "Yiğithan Doğru"];
  tb(s, "THE FLUENCIFY TEAM", { x: MX + 0.05, y: 5.55, w: 4, h: 0.28, fontSize: 11, bold: true, color: K.marker, charSpacing: 2 });
  tb(s, names.join("  ·  "), { x: MX + 0.05, y: 5.9, w: 11.8, h: 0.4, fontSize: 14, color: K.white });
  tb(s, "fluencify · Türkisch-Deutsche Universität · INF303 Software Engineering · not an official TestDaF offer", { x: MX + 0.05, y: 6.6, w: 11.8, h: 0.3, fontSize: 11, color: K.tinte200 });
}
s.addNotes(
  "SPEAKER: Eren Şimşek · 29:40–30:00, then questions (15 min)\n\n" +
  "Thank you — danke! We are happy to answer your questions.\n\n" +
  "Who answers what:\n" +
  "• Architecture, process, Git/CI, network plan deviation → Eren\n" +
  "• Scrum, sprints, risks, placement test → Emir\n" +
  "• Requirements, use cases, content origin, flashcards → Mert\n" +
  "• Class diagrams, AI quality, calibration, free models, privacy → Muhammed\n" +
  "• Teacher module & live quiz (Yiğithan's part) → Muhammed\n" +
  "• Lesen, simulation, paper TestDaF, presentation mode → Ali\n" +
  "• Hören, Sprechen, tests and test cases → Kayra\n" +
  "If nobody knows: 'Good question — we'll note it for the next phase.'"
);

(async () => {
  await pres.writeFile({ fileName: OUT });
  const { applyTheme } = require(process.env.APPLY_THEME);
  await applyTheme(OUT, THEME);
  console.log("written", OUT);
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
