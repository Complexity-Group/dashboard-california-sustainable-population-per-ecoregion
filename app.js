'use strict';
// Starting slider values. Change these to change what the page opens with.
const DEFAULTS = { reserve: 30, footprint: 2.8 };
const state = { ...DEFAULTS };

const $$ = (q) => document.querySelectorAll(q);
const put = (name, text) => $$(`[data-out="${name}"]`).forEach((el) => { el.textContent = text; });
const people = (n) => n >= 999500 ? (n / 1e6).toFixed(1) + 'M'
  : n >= 1e4 ? Math.round(n / 1e3) + 'K'
  : n >= 1e3 ? (n / 1e3).toFixed(1) + 'K' : String(Math.round(n));
const times = (r) => (r >= 10 ? r.toFixed(0) : r >= 0.1 ? r.toFixed(1) : r.toFixed(2)) + '×';
const color = (r) => r < 0.5 ? '#2f73ad' : r < 1 ? '#9cc4e0' : r < 2 ? '#f3c9a8' : r < 5 ? '#dd7a50' : '#a3301f';

// People supported = capacity × (1 − share reserved) ÷ footprint per person
function estimate({ reserve, footprint }) {
  const keep = 1 - reserve / 100;
  const rows = window.REGIONS.map((r) => {
    const supports = r.capacity_gha * keep / footprint;
    return { name: r.region, code: r.epa_code, now: r.people_now, supports, load: r.people_now / supports };
  }).sort((a, b) => b.supports - a.supports);
  const sum = (list, key) => list.reduce((t, r) => t + r[key], 0);
  const now = sum(rows, 'now'), supports = sum(rows, 'supports');
  return { rows, now, supports, load: now / supports,
    over: rows.filter((r) => r.load > 1).length,
    fit: sum(window.REGIONS, 'capacity_gha') * keep / now };
}

const NS = 'http://www.w3.org/2000/svg';
const svgEl = (tag, attrs, parent) => {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  return parent.appendChild(el);
};
let current;
const box = document.querySelector('.ec-map');
const svg = svgEl('svg', { viewBox: '0 0 460 531', role: 'img' }, box);
const tip = box.appendChild(document.createElement('div'));
tip.className = 'ec-tip';
tip.hidden = true;

const paths = new Map(window.SHAPES.map((s) => {
  const p = svgEl('path', { d: s.path, stroke: '#fff', 'stroke-width': 0.8 }, svg);
  const show = (e) => {
    const r = current.rows.find((x) => x.name === s.region), b = box.getBoundingClientRect();
    tip.replaceChildren(...[r.name, people(r.now) + ' people now', 'Could support ' + people(r.supports), times(r.load) + ' capacity']
      .map((t, i) => { const d = document.createElement('div'); d.textContent = t; if (!i) d.style.fontWeight = 600; return d; }));
    tip.hidden = false;
    tip.style.left = Math.max(0, Math.min(e.clientX - b.left + 12, box.clientWidth - 192)) + 'px';
    tip.style.top = e.clientY - b.top + 14 + 'px';
  };
  p.addEventListener('pointermove', show);
  p.addEventListener('pointerdown', show);
  p.addEventListener('pointerleave', () => { tip.hidden = true; });
  return [s.region, p];
}));
for (const s of window.SHAPES) {
  const g = svgEl('g', { transform: `translate(${s.x},${s.y})`, 'pointer-events': 'none' }, svg);
  svgEl('circle', { r: 10, fill: '#fff', stroke: '#333', 'stroke-width': 0.6 }, g);
  svgEl('text', { 'text-anchor': 'middle', dy: '0.35em', 'font-size': 11, 'font-weight': 600, fill: '#1a1a1a' }, g).textContent = s.epa_code;
}

function render() {
  current = estimate(state);
  put('v-reserve', state.reserve + '%');
  put('v-footprint', state.footprint.toFixed(1) + ' gha');
  put('t-supports', people(current.supports));
  put('t-now', people(current.now));
  put('t-ratio', times(current.load));
  put('t-over', current.over);
  put('t-fit', current.fit.toFixed(2));
  for (const r of current.rows) paths.get(r.name).setAttribute('fill', color(r.load));
  svg.setAttribute('aria-label', 'Map of 13 ecoregions. Residents divided by capacity: '
    + current.rows.map((r) => `${r.name} ${times(r.load)}`).join(', '));
  document.querySelector('[data-out="rows"]').replaceChildren(...current.rows.map((r) => {
    const tr = document.createElement('tr');
    for (const t of [`${r.name} (${r.code})`, people(r.now), people(r.supports), times(r.load)]) tr.insertCell().textContent = t;
    return tr;
  }));
  for (const key of Object.keys(DEFAULTS)) document.getElementById(key).value = state[key];
  $$('[data-set]').forEach((b) => b.setAttribute('aria-pressed', String(Number(b.dataset.val) === state[b.dataset.set])));
}

for (const key of Object.keys(DEFAULTS)) {
  document.getElementById(key).addEventListener('input', (e) => { state[key] = Number(e.target.value); render(); });
}
$$('[data-set]').forEach((b) => b.addEventListener('click', () => { state[b.dataset.set] = Number(b.dataset.val); render(); }));
render();
