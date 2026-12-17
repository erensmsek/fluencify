// Builds PNG assets for the Fluencify deck: wave backgrounds, logo marks, icons.
// Run with NODE_PATH pointing at web/node_modules (react, react-dom, sharp, lucide-react).
const fs = require("fs");
const path = require("path");
const sharp = require("sharp");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const L = require("lucide-react");

const BRAND = process.argv[2]; // web/public/brand
const OUT = path.join(__dirname, "assets");
fs.mkdirSync(OUT, { recursive: true });

// ---------- wave backgrounds (like the Figma cover: 9 waves drifting right) ----------
function wavePath(x0, y0, width, amp, wavelength, phase) {
  const pts = [];
  for (let x = 0; x <= width; x += 8) {
    // envelope: calm at the start, stronger in the middle, calm at the end
    const env = 0.35 + 0.65 * Math.sin((Math.PI * x) / width);
    const y = y0 + amp * env * Math.sin((2 * Math.PI * x) / wavelength + phase);
    pts.push(`${(x0 + x).toFixed(1)},${y.toFixed(1)}`);
  }
  return "M" + pts.join(" L");
}

function wavesSvg({ bg, stroke, opacity, startX = 760, count = 9 }) {
  let paths = "";
  for (let i = 0; i < count; i++) {
    const x0 = startX + i * 14;
    const y0 = 280 + i * 70;
    paths += `<path d="${wavePath(x0, y0, 1500, 34, 520, i * 0.35)}" fill="none" stroke="${stroke}" stroke-width="3" stroke-linecap="round" opacity="${opacity}"/>`;
  }
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><rect width="1920" height="1080" fill="${bg}"/>${paths}</svg>`;
}

// ---------- logo mark variants ----------
function markSvg(headColor, waveColor) {
  const src = fs.readFileSync(path.join(BRAND, "stimme-mark.svg"), "utf8");
  // three paths: head, neck/chin, wave (in this order)
  let n = 0;
  return src
    .replace(/stroke="#2F3FD1"/g, () => {
      n += 1;
      return `stroke="${n === 3 ? waveColor : headColor}"`;
    })
    .replace(/preserveAspectRatio="none" overflow="visible" style="display: block;" /, "");
}

// ---------- icons ----------
function iconSvg(name, color, strokeWidth = 2) {
  const Icon = L[name];
  if (!Icon) throw new Error("missing icon " + name);
  return renderToStaticMarkup(
    React.createElement(Icon, { size: 256, color, strokeWidth, absoluteStrokeWidth: false })
  );
}

const ICONS = {
  // name: [lucide icon, colour]
  lesen: ["BookOpen", "#FFFFFF"],
  hoeren: ["Headphones", "#FFFFFF"],
  schreiben: ["PenLine", "#FFFFFF"],
  sprechen: ["Mic", "#FFFFFF"],
  target: ["Target", "#FFFFFF"],
  sparkles: ["Sparkles", "#FFFFFF"],
  route: ["Route", "#FFFFFF"],
  school: ["School", "#FFFFFF"],
  users: ["Users", "#FFFFFF"],
  layers: ["Layers", "#FFFFFF"],
  calendar: ["CalendarCheck", "#FFFFFF"],
  timer: ["Timer", "#FFFFFF"],
  filetext: ["FileText", "#FFFFFF"],
  gauge: ["Gauge", "#FFFFFF"],
  shield: ["ShieldCheck", "#FFFFFF"],
  presentation: ["Presentation", "#FFFFFF"],
  phone: ["Smartphone", "#FFFFFF"],
  clipboard: ["ClipboardList", "#FFFFFF"],
  key: ["KeyRound", "#FFFFFF"],
  grad: ["GraduationCap", "#FFFFFF"],
  chart: ["ChartColumnIncreasing", "#FFFFFF"],
  euro: ["Euro", "#FFFFFF"],
  globe: ["Globe", "#FFFFFF"],
  compass: ["Compass", "#FFFFFF"],
  lightbulb: ["Lightbulb", "#FFFFFF"],
  wifioff: ["WifiOff", "#FFFFFF"],
  check: ["Check", "#FFFFFF"],
  monitor: ["MonitorPlay", "#FFFFFF"],
  mouse: ["MousePointerClick", "#161E57"],
  eye: ["Eye", "#161E57"],
  user: ["UserRound", "#161E57"],
  flame: ["Flame", "#FFFFFF"],
  repeat: ["Repeat", "#FFFFFF"],
  server: ["Server", "#FFFFFF"],
  gitbranch: ["GitPullRequest", "#FFFFFF"],
  bot: ["BrainCircuit", "#FFFFFF"],
  spell: ["SpellCheck", "#FFFFFF"],
  audio: ["AudioLines", "#FFFFFF"],
  alert: ["TriangleAlert", "#FFFFFF"],
  flask: ["FlaskConical", "#FFFFFF"],
  listchecks: ["ListChecks", "#FFFFFF"],
  award: ["Award", "#FFFFFF"],
  message: ["MessageSquareText", "#FFFFFF"],
  boxes: ["Boxes", "#FFFFFF"],
  network: ["Network", "#FFFFFF"],
  thumbsup: ["ThumbsUp", "#FFFFFF"],
  wrench: ["Wrench", "#FFFFFF"],
  arrow: ["ArrowRight", "#6B7080"],
  arrowwhite: ["ArrowRight", "#FFFFFF"],
};

(async () => {
  await sharp(Buffer.from(wavesSvg({ bg: "#2F3FD1", stroke: "#4255E6", opacity: 0.9 })))
    .png()
    .toFile(path.join(OUT, "bg-tinte.png"));
  await sharp(Buffer.from(wavesSvg({ bg: "#161E57", stroke: "#1E2A80", opacity: 1, startX: 900 })))
    .png()
    .toFile(path.join(OUT, "bg-navy.png"));

  await sharp(Buffer.from(markSvg("#FFFFFF", "#E4F35A")), { density: 1200 })
    .resize({ width: 1400 })
    .png()
    .toFile(path.join(OUT, "mark-white.png"));
  await sharp(Buffer.from(markSvg("#2F3FD1", "#2F3FD1")), { density: 1200 })
    .resize({ width: 1400 })
    .png()
    .toFile(path.join(OUT, "mark-blue.png"));

  for (const [key, [name, color]] of Object.entries(ICONS)) {
    await sharp(Buffer.from(iconSvg(name, color)))
      .resize(256, 256)
      .png()
      .toFile(path.join(OUT, `ic-${key}.png`));
  }
  console.log("assets ok:", fs.readdirSync(OUT).length, "files");
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
