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

