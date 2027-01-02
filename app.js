'use strict';
// Starting slider values. Change these to change what the page opens with.
const DEFAULTS = { reserve: 30, footprint: 2.5 };
// period: 'now' or a decade such as '1990s'. california: use California's own footprint of that time
const state = { ...DEFAULTS, period: 'now', california: false };

const $$ = (q) => document.querySelectorAll(q);
const out = (name) => document.querySelector(`[data-out="${name}"]`);
const put = (name, text) => $$(`[data-out="${name}"]`).forEach((el) => { el.textContent = text; });
const people = (n) => n >= 999500 ? (n / 1e6).toFixed(1) + 'M'
  : n >= 1e4 ? Math.round(n / 1e3) + 'K'
  : n >= 1e3 ? (n / 1e3).toFixed(1) + 'K' : String(Math.round(n));
const times = (r) => (r >= 10 ? r.toFixed(0) : r >= 0.1 ? r.toFixed(1) : r.toFixed(2)) + '×';
const color = (r) => r < 0.5 ? '#3d5ea3' : r < 1 ? '#93abdf' : r < 2 ? '#efc384' : r < 5 ? '#c96f2e' : '#8a3410';
const cell = (row, text) => { const c = row.insertCell(); c.textContent = text; return c; };

// California's footprint per person without built-up land, today (2022) and in each decade, as shown
const NOW_FOOTPRINT = 5.9;
const PERIODS = { now: { regions: window.REGIONS, footprint: NOW_FOOTPRINT } };
for (const d of window.DECADES) {
  PERIODS[d.id] = { ...d, footprint: Math.round(d.footprint * 10) / 10,
    regions: window.REGIONS.map((r) => ({ region: r.region, epa_code: r.epa_code,
      people_now: d.regions[r.epa_code].people, capacity_gha: d.regions[r.epa_code].capacity_gha })) };
}
const standard = (id) => state.california ? PERIODS[id].footprint : state.footprint;

// People supported = capacity × (1 − share reserved) ÷ footprint per person
function estimate(id) {
  const keep = 1 - state.reserve / 100, regions = PERIODS[id].regions;
  const rows = regions.map((r) => {
    const supports = r.capacity_gha * keep / standard(id);
    return { name: r.region, code: r.epa_code, now: r.people_now, supports, load: r.people_now / supports };
  }).sort((a, b) => b.supports - a.supports);
  const sum = (list, key) => list.reduce((t, r) => t + r[key], 0);
  const now = sum(rows, 'now'), supports = sum(rows, 'supports');
  return { rows, now, supports, load: now / supports,
    over: rows.filter((r) => r.load > 1).length,
    fit: sum(regions, 'capacity_gha') * keep / now };
}

const NS = 'http://www.w3.org/2000/svg';
const svgEl = (tag, attrs, parent, text) => {
  const el = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
  if (text !== undefined) el.textContent = text;
  return parent.appendChild(el);
};
const tipIn = (box) => {
  const el = box.appendChild(document.createElement('div'));
  el.className = 'ec-tip';
  el.hidden = true;
  el.show = (lines, x, y) => {
    el.replaceChildren(...lines.map((t, i) => {
      const d = document.createElement('div');
      d.textContent = t;
      if (!i) d.style.fontWeight = 600;
      return d;
    }));
    el.hidden = false;
    el.style.left = Math.max(0, Math.min(x + 12, box.clientWidth - 192)) + 'px';
    el.style.top = y + 14 + 'px';
  };
  return el;
};

let current;
const box = document.querySelector('.ec-map');
const svg = svgEl('svg', { viewBox: '0 0 460 531', role: 'img' }, box);
const tip = tipIn(box);

const paths = new Map(window.SHAPES.map((s) => {
  const p = svgEl('path', { d: s.path }, svg);
  const show = (e) => {
    const r = current.rows.find((x) => x.name === s.region), b = box.getBoundingClientRect();
    tip.show([r.name, people(r.now) + ' residents', 'Could support ' + people(r.supports), times(r.load) + ' capacity'],
      e.clientX - b.left, e.clientY - b.top);
  };
  p.addEventListener('pointermove', show);
  p.addEventListener('pointerdown', show);
  p.addEventListener('pointerleave', () => { tip.hidden = true; });
  return [s.region, p];
}));
for (const s of window.SHAPES) {
  const g = svgEl('g', { transform: `translate(${s.x},${s.y})`, 'pointer-events': 'none' }, svg);
  svgEl('circle', { r: 10 }, g);
  svgEl('text', { 'text-anchor': 'middle', dy: '0.35em' }, g, s.epa_code);
}

// ---- Residents and capacity by year ----
const chartBox = out('chart');
const chart = svgEl('svg', { role: 'img', tabindex: 0 }, chartBox);
const chartTip = tipIn(chartBox);
let plot, pointed = null;

function drawChart() {
  const W = chartBox.clientWidth || 700, H = W < 500 ? 300 : 360;
  const m = { l: 44, r: 12, t: 24, b: 30 };
  const keep = 1 - state.reserve / 100;
  const rows = window.YEARLY.map(([year, now, capacity, footprint]) => ({ year, now,
    supports: capacity * keep / (state.california ? footprint : state.footprint) }));
  const top = Math.max(...rows.map((r) => Math.max(r.now, r.supports)));
  const step = [1e7, 2e7, 5e7].find((s) => top / s <= 6);
  const max = Math.ceil(top / step) * step;
  const first = rows[0].year, last = rows.at(-1).year;
  const x = (year) => m.l + (year - first) / (last - first) * (W - m.l - m.r);
  const y = (n) => H - m.b - n / max * (H - m.t - m.b);
  chart.setAttribute('viewBox', `0 0 ${W} ${H}`);
  chart.replaceChildren();
  const chosen = PERIODS[state.period];
  if (chosen.from) {
    const a = x(Math.max(first, chosen.from - 0.5)), b = x(Math.min(last, chosen.to + 0.5));
    svgEl('rect', { class: 'band', x: a, y: m.t, width: b - a, height: H - m.t - m.b }, chart);
  }
  for (let n = 0; n <= max; n += step) {
    svgEl('line', { class: n ? 'grid' : 'axis', x1: m.l, x2: W - m.r, y1: y(n), y2: y(n) }, chart);
    svgEl('text', { x: m.l - 8, y: y(n), dy: '0.35em', 'text-anchor': 'end' }, chart, n ? n / 1e6 + 'M' : '0');
  }
  for (let year = 1970; year <= 2020; year += 10) {
    svgEl('text', { x: x(year), y: H - 8, 'text-anchor': 'middle' }, chart, year);
  }
  const line = (key, c) => svgEl('path', { class: 'series', stroke: c,
    d: 'M' + rows.map((r) => `${x(r.year).toFixed(1)} ${y(r[key]).toFixed(1)}`).join('L') }, chart);
  line('now', 'var(--old)');
  line('supports', 'var(--new)');
  // Name each line near its right end, on the side away from the other line
  const end = rows.at(-4), above = end.now >= end.supports;
  const name = (key, text, up) => {
    const near = rows.filter((r) => x(r.year) >= W - m.r - 160).map((r) => y(r[key]));
    svgEl('text', { class: 'name', x: W - m.r, 'text-anchor': 'end',
      y: up || Math.max(...near) + 19 > H - m.b - 6 ? Math.max(12, Math.min(...near) - 9) : Math.max(...near) + 19 }, chart, text);
  };
  name('now', 'Residents', above);
  name('supports', 'Could support', !above);
  const mark = svgEl('g', { visibility: 'hidden' }, chart);
  const rule = svgEl('line', { class: 'rule', y1: m.t, y2: H - m.b }, mark);
  const dots = ['var(--old)', 'var(--new)'].map((fill) => svgEl('circle', { r: 4.5, fill, class: 'dot' }, mark));
  chart.setAttribute('aria-label', 'Line chart of residents and of the people California could support, 1961 to 2026. '
    + [0, 9, 19, 29, 39, 49, 59, 65].map((i) => `${rows[i].year}: ${people(rows[i].now)} residents, could support ${people(rows[i].supports)}`).join('; ')
    + '. The left and right arrow keys move through the years.');
  plot = { rows, x, y, W, H, m, rule, dots, mark };
}

function pointAt(i) {
  const { rows, x, y, W, rule, dots, mark } = plot, r = rows[i];
  pointed = i;
  const px = x(r.year), scale = chartBox.clientWidth / W;
  rule.setAttribute('x1', px);
  rule.setAttribute('x2', px);
  dots[0].setAttribute('cx', px);
  dots[0].setAttribute('cy', y(r.now));
  dots[1].setAttribute('cx', px);
  dots[1].setAttribute('cy', y(r.supports));
  mark.setAttribute('visibility', 'visible');
  chartTip.show([String(r.year) + (r.year > 2024 ? ', partly projected' : ''), people(r.now) + ' residents',
    'Could support ' + people(r.supports), times(r.now / r.supports) + ' capacity'],
  px > W / 2 ? px * scale - 214 : px * scale, 90);
}
const unpoint = () => { pointed = null; chartTip.hidden = true; plot.mark.setAttribute('visibility', 'hidden'); };
const follow = (e) => {
  const b = chart.getBoundingClientRect(), { m, W, rows } = plot;
  const t = ((e.clientX - b.left) * W / b.width - m.l) / (W - m.l - m.r);
  pointAt(Math.max(0, Math.min(rows.length - 1, Math.round(t * (rows.length - 1)))));
};
chart.addEventListener('pointermove', follow);
chart.addEventListener('pointerdown', follow);
chart.addEventListener('pointerleave', unpoint);
chart.addEventListener('blur', unpoint);
chart.addEventListener('keydown', (e) => {
  const by = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
  if (!by) return;
  e.preventDefault();
  const end = plot.rows.length - 1;
  pointAt(pointed === null ? (by > 0 ? 0 : end) : Math.max(0, Math.min(end, pointed + by)));
});
new ResizeObserver(() => { drawChart(); chartTip.hidden = true; }).observe(chartBox);

// ---- Decades in which a region was over capacity, in words ----
function overIn(loads) {
  const ids = window.DECADES.map((d) => d.id), over = ids.filter((_, i) => loads[i] > 1);
  if (!over.length) return 'In no decade';
  if (over.length === ids.length) return 'In every decade';
  const a = ids.indexOf(over[0]), b = ids.indexOf(over.at(-1));
  if (b - a + 1 !== over.length) return 'In the ' + over.join(', ');
  return a === b ? 'In the ' + over[0] : b === ids.length - 1 ? 'Since the ' + over[0] : `${over[0]} to ${over.at(-1)}`;
}

function renderDecades() {
  const all = window.DECADES.map((d) => ({ d, e: estimate(d.id) }));
  out('avg-rows').replaceChildren(...all.map(({ d, e }) => {
    const tr = document.createElement('tr');
    tr.classList.toggle('on', d.id === state.period);
    for (const t of [d.id, people(e.now), people(e.supports), times(e.load), PERIODS[d.id].footprint.toFixed(1)]) cell(tr, t);
    return tr;
  }));
  const rows = window.REGIONS.map((r) => {
    const loads = all.map(({ e }) => e.rows.find((x) => x.code === r.epa_code).load);
    return { name: r.region, code: r.epa_code, loads, count: loads.filter((l) => l > 1).length };
  }).sort((a, b) => b.count - a.count || b.loads.at(-1) - a.loads.at(-1));
  out('cross-rows').replaceChildren(...rows.map((r) => {
    const tr = document.createElement('tr');
    cell(tr, `${r.name} (${r.code})`);
    cell(tr, overIn(r.loads));
    r.loads.forEach((l) => {
      const td = cell(tr, times(l)), c = color(l);
      td.style.background = c;
      td.style.color = l >= 0.5 && l < 5 ? '#22211d' : '#fff';
    });
    return tr;
  }));
  const a = all[0].e, b = all.at(-1).e;
  const peak = all.reduce((m, x) => x.e.supports > m.e.supports ? x : m);
  put('trend-text', `From the 1960s to the 2020s, the number of residents rose from ${people(a.now)} to ${people(b.now)}. `
    + `The number California could support went from ${people(a.supports)} `
    + (peak === all[0] || peak === all.at(-1) ? '' : `in the 1960s to ${people(peak.e.supports)} in the ${peak.d.id} and then `)
    + `to ${people(b.supports)}${peak === all[0] || peak === all.at(-1) ? '' : ' in the 2020s'}, `
    + (state.california ? 'at California’s own footprint in each year.' : `at ${state.footprint.toFixed(1)} gha per person in every year.`));
}

function render() {
  current = estimate(state.period);
  const { period } = state, chosen = PERIODS[period], past = period !== 'now' && period !== '2020s';
  const footprint = standard(period);
  put('v-reserve', state.reserve + '%');
  put('v-footprint', footprint.toFixed(1) + ' gha');
  put('t-when', period === 'now' ? 'today' : period);
  // Keeps the "s" of a decade small in a label set in capitals
  document.querySelector('.eyebrow [data-out="t-when"]').classList.toggle('lc', period !== 'now');
  put('t-lead', period === 'now' ? 'California’s own land and waters could support about'
    : `In the ${period}, California’s own land and waters could ${past ? 'have supported' : 'support'} about`);
  put('t-supports', people(current.supports));
  put('t-detail', period === 'now'
    ? `That is with the settings below. About ${people(current.now)} people live there now.`
    : `That is with the settings below, on average from ${chosen.from} to ${chosen.to}. About ${people(current.now)} people lived there.`
      + (chosen.to > 2024 ? ' The figures for 2025 and 2026 are partly projected.' : '')
      + (chosen.from < 1990 ? ' The figures for each region are rougher in this decade, because yearly land-cover maps start in 1985 and forest surveys were few.' : ''));
  put('california', chosen.footprint.toFixed(1) + (period === 'now' ? ' California' : ` California in the ${period}`));
  put('t-ratio', times(current.load));
  put('n-ratio', `The population ${period === 'now' ? 'today' : 'of the ' + period} compared with what the state could support`);
  put('t-over', current.over);
  put('t-fit', current.fit.toFixed(2));
  put('n-fit', `Footprint per person (gha) at which the population ${period === 'now' ? 'today' : 'of the ' + period} would fit`);
  for (const r of current.rows) paths.get(r.name).setAttribute('fill', color(r.load));
  svg.setAttribute('aria-label', 'Map of 13 ecoregions. Residents divided by capacity: '
    + current.rows.map((r) => `${r.name} ${times(r.load)}`).join(', '));
  out('rows').replaceChildren(...current.rows.map((r) => {
    const tr = document.createElement('tr');
    for (const t of [`${r.name} (${r.code})`, people(r.now), people(r.supports), times(r.load)]) cell(tr, t);
    return tr;
  }));
  renderDecades();
  drawChart();
  document.getElementById('reserve').value = state.reserve;
  document.getElementById('footprint').value = footprint;
  const press = (b, on) => b.setAttribute('aria-pressed', String(on));
  $$('[data-set]').forEach((b) => press(b, Number(b.dataset.val) === state[b.dataset.set]
    && !(b.dataset.set === 'footprint' && state.california)));
  $$('[data-california]').forEach((b) => press(b, state.california || state.footprint === chosen.footprint));
  $$('[data-period]').forEach((b) => press(b, b.dataset.period === period));
}

const set = (key, value) => {
  state[key] = value;
  if (key === 'footprint') state.california = false;
  render();
};
for (const key of Object.keys(DEFAULTS)) {
  document.getElementById(key).addEventListener('input', (e) => set(key, Number(e.target.value)));
}
$$('[data-set]').forEach((b) => b.addEventListener('click', () => set(b.dataset.set, Number(b.dataset.val))));
$$('[data-california]').forEach((b) => b.addEventListener('click', () => set('california', true)));
$$('[data-period]').forEach((b) => b.addEventListener('click', () => {
  set('period', b.dataset.period);
  history.replaceState(null, '', state.period === 'now' ? location.pathname : '#' + state.period);
}));
// A link such as #1990s opens that decade
const fromLink = () => {
  const id = location.hash.slice(1);
  if (Object.hasOwn(PERIODS, id)) state.period = id;
  render();
};
addEventListener('hashchange', fromLink);
fromLink();
