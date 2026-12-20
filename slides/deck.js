/* Pasos, guirnalda, nieve y efectos de la presentación. Sin dependencias, salvo reveal.js. */
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const printing = /print-pdf/.test(location.search);
const sections = [...document.querySelectorAll(".slides > section")];
const COLORS = ["#d91c24", "#f4c430", "#2f9d70", "#ff8a66"];

/* Una sección con data-steps="3" avanza en tres pulsaciones. Los elementos con data-at="n" se activan en la n. */
for (const section of sections) {
  for (let i = 0; i < Number(section.dataset.steps || 0); i++) {
    const step = document.createElement("span");
    step.className = "fragment step";
    step.dataset.fragmentIndex = i;
    section.append(step);
  }
  if (!section.classList.contains("dark") && !section.classList.contains("block")) {
    section.insertAdjacentHTML("beforeend",
      '<div class="foot"><img src="assets/fuge.webp" alt=""><span>Fabric User Group ESP</span><span>Fabric Christmas Presents 2026</span></div>');
  }
}

/* Efectos: el texto final está siempre en el HTML; solo se anima cómo llega. */
function animate(el, ms, frame) {
  const text = (el.dataset.text ??= el.textContent);
  if (still || printing) return;
  const run = (el.run = (el.run || 0) + 1);
  const start = performance.now();
  (function tick(now) {
    if (el.run !== run) return;
    const t = Math.min(1, Math.max(0, (now - start) / ms));
    el.textContent = t < 1 ? frame(text, t) : text;
    if (t < 1) requestAnimationFrame(tick);
  })(start);
}
const HEX = "0123456789abcdef";
const effects = {
  scramble: el => animate(el, 900, (text, t) =>
    [...text].map((c, i) => (c === " " || i / text.length < t * 1.2 - 0.2 ? c : HEX[(Math.random() * 16) | 0])).join("")),
  type: el => animate(el, 260 + el.textContent.length * 16, (text, t) => text.slice(0, Math.ceil(text.length * t))),
  count: el => animate(el, 1100, (text, t) =>
    Math.round(Number(text.replace(/\D/g, "")) * (1 - (1 - t) ** 3)).toLocaleString("es-ES", { useGrouping: "always" }) + " €"),
};

function applySteps(section) {
  const done = printing ? Infinity : section.querySelectorAll(".step.visible").length;
  for (const el of section.querySelectorAll("[data-at]")) {
    const on = done >= Number(el.dataset.at);
    el.classList.toggle("cur", done === Number(el.dataset.at));
    if (el.classList.contains("on") === on) continue;
    el.classList.toggle("on", on);
    if (on && el.dataset.effect) effects[el.dataset.effect](el);
  }
}

/* Guirnalda: hace de barra de progreso y de índice */
const garland = document.getElementById("garland");
function drawGarland() {
  const w = innerWidth, gap = w / sections.length, spans = Math.max(3, Math.round(w / 260));
  const size = Math.min(1.2, gap / 26, innerHeight / 720);
  const wire = x => (8 + 15 * Math.sin(Math.PI * (((x / w) * spans) % 1))) * size;
  let d = `M0 ${wire(0)}`;
  for (let x = 4; x <= w; x += 4) d += `L${x} ${wire(Math.min(x, w - 0.01)).toFixed(1)}`;
  garland.innerHTML = `<svg><path class="wire" d="${d}"/>${sections.map((section, i) => {
    const x = gap * (i + 0.5);
    const title = section.querySelector("h1,h2").innerHTML.replace(/<br>/g, " ").replace(/\s+/g, " ").trim();
    return `<a href="#/${section.id}" style="--c:${COLORS[i % 4]};--i:${i}" aria-label="${i + 1}. ${title}"><title>${title}</title>
      <g transform="translate(${x.toFixed(1)} ${wire(x).toFixed(1)}) scale(${size})"><rect class="hit" x="-13" y="-8" width="26" height="44" rx="6"/>
      <g class="bulb"><circle class="glow" cy="13" r="14"/><rect class="cap" x="-3" y="-1" width="6" height="6" rx="1"/><ellipse class="glass" cy="12" rx="5.5" ry="8"/></g></g></a>`;
  }).join("")}</svg>`;
  light();
}
function light() {
  const now = Reveal.getIndices().h || 0;
  garland.querySelectorAll("a").forEach((a, i) => {
    a.classList.toggle("lit", i <= now);
    a.classList.toggle("now", i === now);
    if (i === now) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
}

/* Nieve, solo en la portada y en el cierre */
const snow = document.getElementById("snow");
const ctx = snow.getContext("2d");
const flakes = Array.from({ length: 70 }, () => ({
  x: Math.random(), y: Math.random(), r: 1 + Math.random() * 2.6, v: 0.02 + Math.random() * 0.04, p: Math.random() * 7,
}));
let snowing = false, last = 0;
function fall(now) {
  if (!snowing) return;
  const dt = Math.min(0.05, Math.max(0, (now - last) / 1000));
  last = now;
  if (snow.width !== innerWidth || snow.height !== innerHeight) { snow.width = innerWidth; snow.height = innerHeight; }
  ctx.clearRect(0, 0, snow.width, snow.height);
  ctx.fillStyle = "rgba(255,255,255,.55)";
  for (const f of flakes) {
    f.y = (f.y + f.v * dt) % 1.02;
    ctx.beginPath();
    ctx.arc((f.x + Math.sin(now / 2600 + f.p) * 0.012) * snow.width, f.y * snow.height, f.r, 0, 7);
    ctx.fill();
  }
  requestAnimationFrame(fall);
}

function enter(section) {
  const root = document.documentElement;
  const snowy = section.matches(".hero, .thanks") && !still && !printing; // la plantilla cierra con copos
  root.classList.toggle("on-color", section.classList.contains("block"));
  root.classList.toggle("party", section.id === "gracias");
  root.classList.toggle("snowing", snowy);
  if (snowy && !snowing) { last = performance.now(); requestAnimationFrame(fall); }
  snowing = snowy;
  applySteps(section);
  light();
}

Reveal.on("ready", () => {
  sections.forEach(applySteps);
  drawGarland();
  enter(Reveal.getCurrentSlide());
});
Reveal.on("slidechanged", e => enter(e.currentSlide));
Reveal.on("fragmentshown", e => applySteps(e.fragment.closest("section")));
Reveal.on("fragmenthidden", e => applySteps(e.fragment.closest("section")));

Reveal.initialize({
  width: 1280, height: 720, margin: 0, center: false,
  hash: true, controls: false, progress: false, slideNumber: false,
  transition: still ? "none" : "fade", transitionSpeed: "fast", backgroundTransition: "fade",
  scrollActivationWidth: null, // su vista con scroll no respeta estos estilos
  pdfSeparateFragments: false,
  plugins: [RevealNotes],
}).then(() => addEventListener("resize", drawGarland));

// Botón de pantalla completa, arriba a la derecha y fuera del lienzo que escala reveal.js.
// No aparece al exportar a PDF, dentro de un iframe (la vista del ponente carga así el deck)
// ni en navegadores sin la API, como Safari en iPhone. La tecla F sigue funcionando.
(() => {
  if (printing || window.self !== window.top || !document.fullscreenEnabled) return;
  const button = document.createElement("button");
  button.type = "button";
  button.className = "fs-button";
  button.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/></svg>Pantalla completa';
  button.addEventListener("click", () => {
    button.blur(); // para que la barra espaciadora siga pasando diapositivas
    document.documentElement.requestFullscreen().catch(() => {});
  });
  const sync = () => { button.hidden = Boolean(document.fullscreenElement); };
  document.addEventListener("fullscreenchange", sync);
  sync();
  document.body.append(button);
})();
