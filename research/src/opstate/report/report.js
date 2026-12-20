// Report page logic: recording selector, overview, flights table, signal charts with a shared
// time axis, flight map, control statistics and the face clip tied to the charts.
// Plain DOM and SVG; all text from the data goes in through textContent.
(function () {
'use strict';
const R = window.REPORT;
const INDEX = R.index || {recordings: []};
const DEFS = INDEX.defs || {};
const DASH = '–';
const S = {rec: null, flight: null, zoom: false, view: null, hover: null, play: null, charts: [], onCursor: []};

// ---------------------------------------------------------------- helpers
function build(make, tag, props, kids) {
  const e = make(tag);
  for (const k in (props || {})) {
    const v = props[k];
    if (v == null || v === false) continue;
    if (k === 'text') e.textContent = v;
    else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    e.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
  }
  return e;
}
const h = (tag, props, ...kids) => build(t => document.createElement(t), tag, props, kids);
const s = (tag, props, ...kids) => build(t => document.createElementNS('http://www.w3.org/2000/svg', t), tag, props, kids);
const $ = id => document.getElementById(id);
function put(el, ...kids) { el.replaceChildren(...kids.flat(Infinity).filter(k => k != null && k !== false)); }
const ok = v => v != null && isFinite(v);
const pad2 = n => String(n).padStart(2, '0');
const fmt = {
  n: (v, d) => ok(v) ? Number(v).toFixed(d || 0) : DASH,
  pct: v => ok(v) ? Math.round(v * 100) + '%' : DASH,
  clock: t => { if (!ok(t)) return DASH; const d = new Date(t * 1000); return pad2(d.getHours()) + ':' + pad2(d.getMinutes()) + ':' + pad2(d.getSeconds()); },
  date: t => ok(t) ? new Date(t * 1000).toLocaleDateString('en-GB', {day: 'numeric', month: 'short', year: 'numeric'}) : DASH,
  ms: sec => { if (!ok(sec)) return DASH; const neg = sec < 0; sec = Math.abs(sec); const m = Math.floor(sec / 60); return (neg ? '−' : '') + m + ':' + pad2(Math.floor(sec - m * 60)); },
  dur: sec => { if (!ok(sec)) return DASH; if (sec < 90) return Math.round(sec) + ' s'; const m = Math.round(sec / 60); return m < 90 ? m + ' min' : Math.floor(m / 60) + ' h ' + pad2(m % 60) + ' min'; },
  bytes: n => { if (!ok(n)) return DASH; const u = ['B', 'KB', 'MB', 'GB']; let i = 0; while (n >= 1000 && i < 3) { n /= 1000; i++; } return (i ? n.toFixed(n < 10 ? 2 : n < 100 ? 1 : 0) : n) + ' ' + u[i]; },
};
const rel = t => fmt.ms(t - S.rec.t0);
const cssVar = name => 'var(--' + name + ')';
const OUTCOME = {
  success: ['good', 'answered correctly'], late: ['warning', 'answered late'], wrong: ['serious', 'wrong answer'],
  missed: ['critical', 'missed'], unresolved: ['none', 'unresolved'], not_presented: ['none', 'not presented'],
};
const EMOTIONS = ['neutral', 'happiness', 'surprise', 'sadness', 'anger', 'disgust', 'fear'];
const EMOTION_COLOUR = ['muted', 's1', 's2', 's3', 's4', 's5', 's6'];

// a marker shape per state, so a state never depends on colour alone
function mark(state, x, y, r) {
  const fill = state === 'none' ? 'var(--surface)' : cssVar(state);
  const common = {fill: fill, stroke: state === 'none' ? 'var(--ink-2)' : 'var(--surface)', 'stroke-width': state === 'none' ? 1.5 : 2, 'paint-order': 'stroke'};
  if (state === 'warning') return s('path', Object.assign({d: `M${x},${y - r - 1}L${x + r + 1},${y}L${x},${y + r + 1}L${x - r - 1},${y}Z`}, common));
  if (state === 'serious') return s('path', Object.assign({d: `M${x},${y - r - 1}L${x + r + 1},${y + r}L${x - r - 1},${y + r}Z`}, common));
  if (state === 'critical') return s('rect', Object.assign({x: x - r, y: y - r, width: 2 * r, height: 2 * r}, common));
  return s('circle', Object.assign({cx: x, cy: y, r: r}, common));
}
function status(state, label) {
  return h('span', {class: 'st'}, s('svg', {width: 12, height: 12, viewBox: '0 0 12 12', style: 'vertical-align:-1px;margin-right:4px'}, mark(state, 6, 6, 3.5)), label);
}
function keyItem(kind, colour, label) {
  return h('span', {class: 'key'}, h('i', {class: kind, style: (kind === 'line' ? 'border-color:' : 'background:') + colour}), label);
}
function keyMark(state, label) {
  return h('span', {class: 'key'}, s('svg', {width: 12, height: 12}, mark(state, 6, 6, 3.5)), label);
}

// tooltip
const tip = $('tip');
function showTip(e, title, rows) {
  put(tip, h('div', {class: 't', text: title}), (rows || []).map(r =>
    h('div', {class: 'row'}, h('span', null, r.colour ? h('i', {class: 'line', style: 'border-color:' + r.colour}) : null, r.name), h('b', {text: r.value}))));
  tip.style.display = 'block';
  const w = tip.offsetWidth, hh = tip.offsetHeight;
  let x = e.clientX + 14, y = e.clientY + 14;
  if (x + w > innerWidth - 8) x = e.clientX - w - 14;
  if (y + hh > innerHeight - 8) y = e.clientY - hh - 14;
  tip.style.left = Math.max(4, x) + 'px';
  tip.style.top = Math.max(4, y) + 'px';
}
const hideTip = () => { tip.style.display = 'none'; };
function tipOn(el, title, rows) {
  el.addEventListener('pointermove', e => { e.stopPropagation(); showTip(e, typeof title === 'function' ? title() : title, typeof rows === 'function' ? rows() : rows); });
  el.addEventListener('pointerleave', hideTip);
  return el;
}

function flightLabel(f, long) {
  const n = f.number != null ? 'Flight ' + f.number : 'Flight';
  const extra = f.status !== 'counted' ? ' (' + f.status + ')' : '';
  return long ? [n + extra, f.phase, f.level, f.course ? 'course ' + f.course : null].filter(Boolean).join(' · ') : n + extra;
}
function recTitle(r) {
  if (r.kind === 'free') return 'Free flight';
  if (r.kind === 'loose') return 'Flights without a session log';
  return 'Session ' + r.key;
}
// rest, rating and flight spans of the recording in time order
function segments(rec) {
  const out = rec.spans.map(sp => ({kind: sp.kind, t0: sp.t0, t1: sp.t1, span: sp,
    label: sp.kind === 'flight' ? 'flight ' + (sp.number != null ? sp.number : '') + ' (no folder)' : sp.kind}));
  for (const f of rec.flights) if (ok(f.span[0]) && ok(f.span[1])) out.push({kind: 'flight', t0: f.span[0], t1: f.span[1], flight: f, label: flightLabel(f)});
  return out.sort((a, b) => a.t0 - b.t0);
}
function segmentAt(rec, t) {
  const all = segments(rec);
  return all.find(g => g.kind === 'flight' && t >= g.t0 && t <= g.t1) || all.find(g => t >= g.t0 && t <= g.t1) || null;
}
const SEG_FILL = {rest: 's3', rating: 's2', flight: 's1'};
function timeStep(span, max) {
  return [1, 2, 5, 10, 15, 30, 60, 120, 300, 600, 900, 1800, 3600, 7200].find(st => span / st <= max) || 14400;
}
function niceStep(span, target) {
  const raw = span / target, p = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / p;
  return (m < 1.5 ? 1 : m < 3.5 ? 2 : m < 7.5 ? 5 : 10) * p;
}
function nearest(ts, t) {
  let lo = 0, hi = ts.length - 1;
  if (hi < 0) return -1;
  while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (ts[mid] <= t) lo = mid; else hi = mid; }
  return Math.abs(ts[lo] - t) <= Math.abs(ts[hi] - t) ? lo : hi;
}

// ---------------------------------------------------------------- recording selector
function renderRecordings() {
  $('title').textContent = 'Recordings of ' + (INDEX.user || '?');
  const box = $('recordings');
  if (!INDEX.recordings.length) {
    put(box, );
    put($('main'), h('section', {class: 'card'}, h('h2', {text: 'No recordings'}),
      h('p', {class: 'empty'}, 'The folder ', h('code', {text: INDEX.folder || ''}), ' holds no session log, no session video and no flight folder yet.')));
    return;
  }
  put(box, INDEX.recordings.map(r => h('button', {class: 'rec', 'data-id': r.id, 'aria-pressed': 'false', onclick: () => selectRecording(r.id)},
    h('b', {text: recTitle(r) + (ok(r.t0) ? ' · ' + fmt.date(r.t0) : '')}),
    h('span', {text: (ok(r.t0) ? fmt.clock(r.t0).slice(0, 5) + ', ' : '') + fmt.dur(r.duration) + ', ' + r.counted + (r.counted === 1 ? ' flight' : ' flights') + (r.attempts > r.counted ? ' + ' + (r.attempts - r.counted) + ' not counted' : '')}),
    h('span', {text: (r.video ? 'video' : 'no video') + ', ' + (r.extracted ? 'signals extracted' : 'no signals')}))));
}
function selectRecording(id, flightId, zoom) {
  const entry = INDEX.recordings.find(r => r.id === id) || INDEX.recordings[0];
  if (!entry) return;
  for (const b of $('recordings').children) b.setAttribute('aria-pressed', String(b.dataset.id === entry.id));
  const go = () => showRecording(R.data[entry.id], flightId, zoom);
  if (R.data[entry.id]) return go();
  put($('main'), h('p', {class: 'empty', text: 'Loading ' + entry.file + ' …'}));
  R.onload = loaded => { if (loaded === entry.id) go(); };
  document.head.append(h('script', {src: entry.file, onerror: () => put($('main'), h('p', {class: 'empty', text: 'Could not load ' + entry.file + '. Run the generator again.'}))}));
}
function showRecording(rec, flightId, zoom) {
  player.stop();
  S.rec = rec;
  S.flight = rec.flights.find(f => f.id === flightId) || rec.flights.find(f => f.status === 'counted') || rec.flights[0] || null;
  S.zoom = !!zoom && !!S.flight;
  S.hover = null;
  S.play = null;
  put($('main'), 
    h('section', {class: 'card', id: 'overview'}), h('section', {class: 'card', id: 'flights'}),
    h('section', {class: 'card', id: 'signals'}), h('section', {class: 'card', id: 'flight'}),
    h('section', {class: 'card', id: 'controls'}));
  renderOverview();
  renderFlights();
  renderSignals();
  renderFlight();
  renderFooter();
  if (S.flight) cueFlight();
  saveState();
}
function selectFlight(id, zoom) {
  S.flight = S.rec.flights.find(f => f.id === id) || S.flight;
  S.zoom = zoom;
  for (const tr of document.querySelectorAll('table.flights tr.pick')) tr.classList.toggle('selected', tr.dataset.id === id);
  renderSignals();
  renderFlight();
  cueFlight();
  saveState();
}
function cueFlight() {
  const f = S.flight;
  const clip = (S.rec.clips || []).find(c => c.name === f.id);
  if (clip) player.show(clip, 0);
  setPlay(clip ? clip.t0 : (f.armed || f.span[0]));
}
function saveState() {
  const parts = ['rec=' + encodeURIComponent(S.rec.id)];
  if (S.flight) parts.push('flight=' + encodeURIComponent(S.flight.id));
  if (S.zoom) parts.push('zoom=1');
  history.replaceState(null, '', '#' + parts.join('&'));
}

// ---------------------------------------------------------------- overview
function tile(label, value, more) {
  return h('div', {class: 'tile'}, h('div', {class: 'label', text: label}), h('div', {class: 'value', text: value}), more ? h('div', {class: 'more', text: more}) : null);
}
function renderOverview() {
  const rec = S.rec, cam = rec.camera || {}, kss = rec.kss || {};
  const uncounted = rec.flights.length - rec.counted;
  const box = $('overview');
  put(box, 
    h('h2', {text: recTitle(rec) + ' · overview'}),
    h('div', {class: 'tiles'},
      tile('Date', fmt.date(rec.t0), ok(rec.t0) ? 'from ' + fmt.clock(rec.t0) + ' to ' + fmt.clock(rec.t1) : null),
      tile('Duration', fmt.dur(rec.duration), rec.video && ok(rec.video.frames) ? rec.video.frames + ' video frames, ' + fmt.n(rec.video.rate, 1) + ' per second' : 'no video'),
      tile('Flights', String(rec.counted), uncounted ? uncounted + ' more attempt' + (uncounted > 1 ? 's' : '') + ' not counted' : 'every attempt counts'),
      tile('Profile', rec.profile || DASH, rec.kind === 'session' ? 'plan.json' : null),
      tile('Camera', cam.camera || DASH, ok(cam.rate) ? fmt.n(cam.rate, 1) + ' frames/s at the camera check' : (rec.camera ? null : 'no camera check in the log')),
      tile('Sleepiness (KSS, 1 to 9)', (kss.start != null ? kss.start : DASH) + ' → ' + (kss.end != null ? kss.end : DASH), rec.kind === 'session' ? 'at the start → at the end' : 'asked in planned sessions only')),
    h('div', {class: 'timeline', id: 'timeline'}),
    rec.notes.length ? h('ul', {class: 'notes'}, rec.notes.map(n => h('li', {text: n}))) : null,
    h('div', {class: 'cols'}, renderQuestionnaire(rec), renderFiles(rec)));
  drawTimeline();
}
function renderQuestionnaire(rec) {
  const q = rec.questionnaire;
  if (!q) return h('div', null, h('h3', {text: 'Questionnaire after the session'}), h('p', {class: 'empty', text: rec.kind === 'session' ? 'No questionnaire file and no session_questionnaire event for this session.' : 'Only planned sessions have a questionnaire.'}));
  return h('div', null, h('h3', {text: 'Questionnaire after the session'}), h('div', {class: 'scroll'}, h('table', null,
    h('thead', null, h('tr', null, h('th', {text: 'Question'}), h('th', {text: 'Answer'}))),
    h('tbody', null, q.map(a => h('tr', null, h('td', null, a.label || a.key, a.label ? h('div', {class: 'dim', text: a.key}) : null),
      h('td', {text: a.value === '' || a.value == null ? DASH : String(a.value)})))))),
    h('p', {class: 'caption', text: 'Source: ' + q[0].source}));
}
function renderFiles(rec) {
  const folders = rec.files.filter(f => f.what === 'flight folder' && f.present);
  let rows = rec.files.filter(f => f.what !== 'flight folder');
  const extraction = rows.filter(f => f.what === 'extraction');
  if (extraction.length && extraction.every(f => !f.present)) {       // not extracted: one line, not eight
    const at = rows.indexOf(extraction[0]);
    rows = rows.filter(f => f.what !== 'extraction');
    rows.splice(at, 0, {name: extraction[0].name.replace(/[^/]+$/, ''), what: 'extraction (not run yet)', present: false});
  }
  if (folders.length) rows.push({name: folders.length + ' flight folder' + (folders.length > 1 ? 's' : ''), what: 'telemetry, events, summary, ratings', present: true, size: folders.reduce((a, f) => a + f.size, 0), modified: Math.max(...folders.map(f => f.modified))});
  const stem = rec.video ? rec.video.name.replace(/\.mkv$/, '') : null;
  const short = name => stem && name.indexOf('extract/' + stem + '/') === 0 ? 'extract/…/' + name.slice(stem.length + 9) : name;
  return h('div', null, h('h3', {text: 'Files'}), h('div', {class: 'scroll'}, h('table', {class: 'files'},
    h('thead', null, h('tr', null, h('th', {text: 'File'}), h('th', {text: 'Content'}), h('th', {class: 'n', text: 'Size'}), h('th', {text: 'Written'}))),
    h('tbody', null, rows.map(f => h('tr', {class: f.present ? null : 'absent'}, h('td', {text: short(f.name), title: f.name}), h('td', {text: f.what}),
      h('td', {class: 'n', text: f.present ? fmt.bytes(f.size) : 'missing'}), h('td', {text: f.present ? fmt.date(f.modified).replace(/ \d{4}$/, '') + ', ' + fmt.clock(f.modified).slice(0, 5) : DASH})))))),
    stem ? h('p', {class: 'caption', text: 'extract/…/ stands for extract/' + stem + '/'}) : null);
}
function drawTimeline() {
  const rec = S.rec, box = $('timeline');
  const segs = segments(rec);
  if (!segs.length || !ok(rec.duration)) { put(box, h('p', {class: 'empty', text: 'No rest, flight or rating spans to draw.'})); return; }
  if (rec.duration > 6 * 3600) { put(box, h('p', {class: 'empty', text: 'These flights were flown at separate times (' + fmt.date(rec.t0) + ' to ' + fmt.date(rec.t1) + '), so they have no common time line.'})); return; }
  const W = box.clientWidth || 1000, L = 8, w = W - 16, x = t => L + (t - rec.t0) / rec.duration * w;
  const svg = s('svg', {width: W, height: 62, role: 'img', 'aria-label': 'Time line of the recording'});
  svg.append(s('line', {x1: L, x2: L + w, y1: 39.5, y2: 39.5, stroke: 'var(--axis)'}));
  const step = timeStep(rec.duration, 12);
  for (let t = 0; t <= rec.duration; t += step) {
    svg.append(s('line', {x1: x(rec.t0 + t), x2: x(rec.t0 + t), y1: 39, y2: 43, stroke: 'var(--axis)'}), s('text', {x: x(rec.t0 + t), y: 55, 'text-anchor': t ? 'middle' : 'start', text: fmt.ms(t)}));
  }
  for (const g of segs) {
    const x0 = x(g.t0) + 1, wd = Math.max(1, x(g.t1) - x(g.t0) - 2);
    const dim = g.flight && g.flight.status !== 'counted';
    const fill = dim ? 'var(--s1-light)' : cssVar(SEG_FILL[g.kind]);
    const r = s('rect', {x: x0, y: 6, width: wd, height: 28, rx: 4, fill: fill, tabindex: g.flight ? 0 : null, style: g.flight ? 'cursor:pointer' : null});
    const title = g.label + (g.flight && g.flight.level ? ' · ' + g.flight.level : '');
    tipOn(r, title, [{name: 'from', value: rel(g.t0) + ' (' + fmt.clock(g.t0) + ')'}, {name: 'length', value: fmt.dur(g.t1 - g.t0)}]);
    if (g.flight) r.addEventListener('click', () => selectFlight(g.flight.id, true));
    svg.append(r);
    const text = g.flight ? (g.flight.number != null ? g.flight.number : '') + (g.flight.level ? ' ' + g.flight.level : '') : g.kind;
    if (wd > text.length * 6.6 + 10) svg.append(s('text', {x: x0 + 6, y: 24, class: dim ? 'inside-dark' : 'inside', 'pointer-events': 'none', text: text}));
  }
  put(box, svg, h('div', {class: 'legend'}, keyItem('box', 'var(--s3)', 'rest'), keyItem('box', 'var(--s1)', 'flight (number and level)'),
    keyItem('box', 'var(--s1-light)', 'attempt that does not count (restarted, void, repeated)'), keyItem('box', 'var(--s2)', 'rating after the flight'),
    h('span', {text: 'Time from the start of the recording, min:s. Click a flight to select it.'})));
}

// ---------------------------------------------------------------- flights table
function webcamCells(w, sep) {
  if (!w) return [h('td', {class: sep ? 'sep' : null, text: DASH, title: 'no extracted signals for this span'}), h('td', {class: 'n', text: DASH}), h('td', {class: 'n', text: DASH})];
  let pulse;
  if (w.pulse_measurable === true && ok(w.pulse_hr)) pulse = h('td', {class: sep ? 'sep' : null, title: fmt.pct(w.pulse_pass_share) + ' of the 15 s windows pass the quality gate'}, h('b', {text: fmt.n(w.pulse_hr, 0)}), ' bpm');
  else if (w.pulse_measurable === false) pulse = h('td', {class: sep ? 'sep' : null, title: 'a pulse is given only when at least ' + fmt.pct(DEFS.pulse_min_share) + ' of the 15 s windows pass the quality gate'}, 'not measurable', h('div', {class: 'dim', text: fmt.pct(w.pulse_pass_share) + ' pass'}));
  else pulse = h('td', {class: sep ? 'sep' : null, text: DASH, title: 'no 15 s pulse windows (pulse15.parquet) for this span'});
  return [pulse, h('td', {class: 'n', text: fmt.n(w.blinks_per_min, 1)}), h('td', {class: 'n', text: fmt.n(w.strain, 2)})];
}
function flightRow(f) {
  const m = f.summary || {}, r = f.ratings || {}, counted = f.status === 'counted';
  const answered = ok(m.distractions_presented) ? (m.distractions_presented === 0 ? 'none' : m.distractions_success + ' of ' + m.distractions_presented) : DASH;
  const rest = ['wrong', 'late', 'missed', 'unresolved'].filter(k => m['distractions_' + k] > 0).map(k => m['distractions_' + k] + ' ' + k).join(', ');
  const tlx = r.tlx ? Object.keys(r.tlx).map(k => k + ' ' + r.tlx[k]).join(', ') : null;
  const noRating = f.phase === 'drill' ? 'a drill has no rating' : (counted ? 'no rating saved' : 'only the final attempt is rated');
  const rate = (v, d) => h('td', {class: 'n', text: fmt.n(v, d), title: ok(v) ? (f.rating_source ? 'from ' + f.rating_source : null) : noRating});
  const started = f.armed || f.span[0];
  const tr = h('tr', {class: 'pick' + (counted ? '' : ' uncounted') + (S.flight && S.flight.id === f.id ? ' selected' : ''), 'data-id': f.id, tabindex: 0,
      onclick: () => selectFlight(f.id, true), onkeydown: e => { if (e.key === 'Enter') selectFlight(f.id, true); }},
    h('td', null, h('b', {text: f.number != null ? String(f.number) : DASH}),
      h('span', {class: 'dim', text: ' ' + (S.rec.duration > 20 * 3600 ? fmt.date(started).replace(/ \d{4}$/, '') + ' ' : '') + fmt.clock(started).slice(0, 5)}),
      counted ? null : h('div', null, h('span', {class: 'tag', text: f.status, title: f.reason}))),
    h('td', null, [f.phase, f.phase === 'drill' && f.stage != null ? f.stage : null].filter(v => v != null).join(' ') || DASH, f.triplet != null ? h('div', {class: 'dim', text: 'triplet ' + f.triplet}) : null),
    h('td', {text: f.level || DASH}), h('td', {text: f.course || DASH}),
    h('td', {class: 'n', title: 'started ' + fmt.clock(started) + (m.ended_by ? ', ended by: ' + m.ended_by : '')}, fmt.ms(m.flight_time_s), m.ended_by && m.ended_by !== 'landed' && counted ? h('div', null, h('span', {class: 'tag', text: m.ended_by})) : null),
    h('td', {class: 'n sep', text: ok(m.gates_passed) ? m.gates_passed + ' of ' + m.gates_total : DASH}),
    h('td', {class: 'n', text: fmt.n(m.route_dev_mean_m, 1), title: ok(m.route_dev_max_m) ? 'largest ' + fmt.n(m.route_dev_max_m, 1) + ' m' : null}),
    h('td', {class: 'n', text: fmt.n(m.impacts)}), h('td', {class: 'n', text: fmt.n(m.upsets)}),
    h('td', null, m.crashed == null ? DASH : m.crashed ? status('critical', 'crash') : 'no'),
    h('td', {text: m.delivered == null ? DASH : m.delivered ? 'yes, ' + fmt.n(m.delivery_offset_m, 1) + ' m' : 'no'}),
    h('td', {text: m.landed_on_pad == null ? DASH : (m.landed_on_pad ? 'on pad, ' : 'off pad, ') + fmt.n(m.landing_distance_m, 1) + ' m'}),
    h('td', {class: 'sep', title: 'answered correctly of presented'}, answered, rest ? h('div', {class: 'dim', text: rest}) : null),
    h('td', {class: 'n', text: fmt.n(m.distraction_response_mean_s, 2)}),
    h('td', {class: 'n', text: fmt.n(m.consequences)}),
    Object.assign(rate(r.stress), {className: 'n sep'}), rate(r.valence), rate(r.arousal),
    h('td', {class: 'n', text: fmt.n(r.tlx_raw, 1), title: tlx || noRating}),
    webcamCells(f.webcam, true));
  return tr;
}
function renderFlights() {
  const rec = S.rec, box = $('flights');
  if (!rec.flights.length) { put(box, h('h2', {text: 'Flights'}), h('p', {class: 'empty', text: 'No flight folder belongs to this recording.'})); return; }
  const counted = rec.flights.filter(f => f.status === 'counted'), other = rec.flights.filter(f => f.status !== 'counted');
  const showOther = h('input', {type: 'checkbox', id: 'showother'});
  const body = h('tbody');
  const fill = () => {
    const rows = rec.spans.filter(sp => sp.kind === 'rest').map(sp => h('tr', {class: 'restrow'}, h('td', null, 'rest', h('span', {class: 'dim', text: ' ' + fmt.clock(sp.t0).slice(0, 5)})), h('td', {text: 'baseline'}), h('td'), h('td'),
      h('td', {class: 'n', text: fmt.ms(sp.t1 - sp.t0)}), h('td', {class: 'sep', colspan: 7}), h('td', {class: 'sep', colspan: 3}), h('td', {class: 'sep', colspan: 4}), webcamCells(sp.webcam, true)));
    for (const f of rec.flights) if (f.status === 'counted' || showOther.checked) rows.push(flightRow(f));
    put(body, ...rows);
  };
  showOther.addEventListener('change', fill);
  showOther.checked = !counted.length || (S.flight && S.flight.status !== 'counted');
  fill();
  const th = (text, cls, title) => h('th', {class: cls, text: text, title: title});
  const missing = rec.flights.filter(f => f.missing.length);
  put(box, 
    h('h2', {text: 'Flights'}),
    h('p', {class: 'sub', text: 'One row per flight that counts. Click a row to focus the charts, the map, the controls and the clip on that flight.'}),
    other.length ? h('label', {class: 'dim'}, showOther, ' show the ' + other.length + ' attempt' + (other.length > 1 ? 's' : '') + ' that do not count (restarted, void, repeated)') : null,
    h('div', {class: 'scroll'}, h('table', {class: 'flights'},
      h('thead', null,
        h('tr', {class: 'group'}, h('th', {colspan: 5, text: 'Flight'}), h('th', {colspan: 7, text: 'Flying'}), h('th', {colspan: 3, text: 'Events (distractions)'}), h('th', {colspan: 4, text: 'Ratings'}), h('th', {colspan: 3, text: 'Webcam'})),
        h('tr', null, th('No.'), th('Phase'), th('Level'), th('Course'), th('Time', 'n', 'armed time, min:s'),
          th('Gates', 'n sep', 'passed of total'), th('Off route', 'n', 'mean distance from the ideal route, m'), th('Impacts', 'n'), th('Upsets', 'n', 'tilt beyond 70 degrees, recovered'), th('Crash'), th('Delivery', null, 'landed in the yard; distance from the drop pad'), th('Landing', null, 'distance from the landing pad'),
          th('Answered', 'sep', 'answered correctly of presented'), th('React.', 'n', 'mean response time to the events, s'), th('Cons.', 'n', 'consequences of unanswered events'),
          th('Stress', 'n sep', '0 to 100'), th('Valence', 'n', '1 unpleasant to 9 pleasant'), th('Arousal', 'n', '1 calm to 9 excited'), th('TLX', 'n', 'raw NASA-TLX, 0 to 100'),
          th('Pulse', 'sep', 'POS, median of the 15 s windows that pass the quality gate'), th('Blinks', 'n', 'blinks per minute'), th('Strain', 'n', 'brow lowering and squint, 0 to 1'))),
      body)),
    missing.length ? h('ul', {class: 'notes'}, missing.map(f => h('li', {text: flightLabel(f) + ' (' + f.id + '): ' + f.missing.join('; ')}))) : null);
}

// ---------------------------------------------------------------- signal charts
const CHARTS = [
  {id: 'pulse', kind: 'pulse', title: 'Pulse', unit: 'beats/min (POS, 10 s windows)', keys: ['pos_hr']},
  {id: 'snr', title: 'Pulse signal quality', unit: 'SNR of POS, dB', series: [{key: 'pos_snr', name: 'SNR', d: 2}], rule: 'gate'},
  {id: 'blink', title: 'Blink rate', unit: 'blinks/min', series: [{key: 'blink_rate', name: 'blinks/min', d: 1}], zero: true},
  {id: 'perclos', title: 'Eye closure (PERCLOS)', unit: '% of the last 60 s with the eyes closed', series: [{key: 'perclos_60s', name: 'PERCLOS %', d: 1, k: 100}], zero: true},
  {id: 'strain', title: 'Facial strain', unit: 'brow lowering and squint, 0 to 1', series: [{key: 'strain', name: 'strain', d: 2}], zero: true},
  {id: 'head', title: 'Head motion', unit: 'degrees/s', series: [{key: 'head_speed', name: 'head speed', d: 1}], zero: true},
  {id: 'body', title: 'Body motion', unit: 'shoulder widths/s', series: [{key: 'body_motion', name: 'body motion', d: 2}], zero: true},
  {id: 'gaze', title: 'Gaze direction', unit: 'eye-look score, about −1 to 1 (not degrees)', symmetric: true,
    series: [{key: 'gaze_h', name: 'horizontal (+ to the person’s left)', d: 2, colour: 's1'}, {key: 'gaze_v', name: 'vertical (+ up)', d: 2, colour: 's2'}]},
  {id: 'gazed', title: 'Gaze dispersion', unit: 'spread of the gaze within the second', series: [{key: 'gaze_dispersion', name: 'dispersion', d: 3}], zero: true},
  {id: 'vit', kind: 'stack', title: 'Emotions, ViT', unit: 'share of each class, 0 to 1', prefix: 'vit_'},
  {id: 'mx', kind: 'stack', title: 'Emotions, mini-Xception', unit: 'share of each class, 0 to 1', prefix: 'mini_xception_'},
];
const LEFT = 52, RIGHT = 10;

function renderSignals() {
  const rec = S.rec, box = $('signals');
  S.charts = [];
  S.onCursor = [];
  const sig = rec.signals, clips = rec.clips || [];
  const timed = ok(rec.duration) && rec.duration <= 6 * 3600;
  if (!sig && !clips.length && !timed) { put(box, h('h2', {text: 'Signals over time'}), h('p', {class: 'empty', text: 'No video, so no webcam signals; the flights of this list have no common time line.'})); return; }
  const f = S.flight;
  S.view = S.zoom && f && ok(f.span[0]) && ok(f.span[1]) ? [f.span[0] - 8, f.span[1] + 8] : [rec.t0, rec.t1];
  if (!(S.view[1] - S.view[0] >= 1)) S.view[1] = S.view[0] + 1;
  const charts = h('div', {class: 'charts', tabindex: 0, 'aria-label': 'Signal charts; arrow keys move the cursor by a second, Enter moves the clip there'});
  const side = h('div', {class: 'side'});
  put(box, 
    h('h2', {text: 'Signals over time'}),
    h('p', {class: 'sub', text: 'Per second, on one time axis (min:s from the start of the recording). Move over the charts to read every signal at that second; click to move the clip there.'}),
    h('div', {class: 'toolbar'},
      h('button', {'aria-pressed': String(!S.zoom), text: 'Whole recording', onclick: () => { S.zoom = false; renderSignals(); saveState(); }}),
      f ? h('button', {'aria-pressed': String(S.zoom), text: flightLabel(f) + ' only', onclick: () => { S.zoom = true; renderSignals(); saveState(); }}) : null,
      h('span', {class: 'legend'}, keyItem('box', 'rgba(37,125,224,0.22)', 'flight'), keyItem('box', 'rgba(0,184,148,0.25)', 'rest'), keyItem('box', 'rgba(244,114,48,0.2)', 'rating'))),
    h('div', {class: 'sig'}, charts, side));
  const W = charts.clientWidth || 900;
  const sc = {W: W, w: W - LEFT - RIGHT, x: t => LEFT + (t - S.view[0]) / (S.view[1] - S.view[0]) * (W - LEFT - RIGHT), t: px => S.view[0] + (px - LEFT) / (W - LEFT - RIGHT) * (S.view[1] - S.view[0])};
  S.sc = sc;
  charts.append(drawLane(sc));
  if (sig) {
    for (const cfg of CHARTS) {
      const keys = cfg.kind === 'stack' ? EMOTIONS.map(e => cfg.prefix + e) : cfg.keys || cfg.series.map(x => x.key);
      if (!keys.some(k => sig[k])) { charts.append(h('div', {class: 'absent-chart', text: cfg.title + ': not in this extraction (' + keys.join(', ') + ').'})); continue; }
      charts.append(drawChart(cfg, sig, sc));
    }
    charts.append(drawAxis(sc), tableView(sig));
  } else {
    charts.append(drawAxis(sc), h('p', {class: 'empty', text: rec.video ? 'Signals not extracted yet for this video: the lane above shows the flight events only.' : 'No video in this recording: the lane above shows the flight events only.'}));
  }
  side.append(player.panel(), h('div', {class: 'readout', id: 'readout'}));
  // pointer: one cursor across every chart
  const timeAt = e => { const r = charts.getBoundingClientRect(); const px = e.clientX - r.left; return px < LEFT - 2 || px > W - RIGHT + 2 ? null : Math.min(S.view[1], Math.max(S.view[0], sc.t(px))); };
  charts.addEventListener('pointermove', e => {
    const t = timeAt(e);
    if (t == null) { setHover(null); hideTip(); return; }
    setHover(t);
    const chart = S.charts.find(c => c.el.contains(e.target));
    const seg = segmentAt(rec, t);
    showTip(e, rel(t) + ' · ' + fmt.clock(t) + (seg ? ' · ' + seg.label : ''), chart ? chart.rows(t) : []);
  });
  charts.addEventListener('pointerleave', () => { setHover(null); hideTip(); });
  charts.addEventListener('click', e => { const t = timeAt(e); if (t != null) seek(t); });
  charts.addEventListener('keydown', e => {
    const step = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if (step) { e.preventDefault(); const base = S.hover != null ? S.hover : (S.play != null ? S.play : S.view[0]); setHover(Math.min(S.view[1], Math.max(S.view[0], base + step * (e.shiftKey ? 10 : 1)))); }
    else if (e.key === 'Enter' && S.hover != null) seek(S.hover);
    else if (e.key === 'Escape') setHover(null);
  });
  const shown = player.clip;
  if (shown) { player.clip = null; player.show(shown, S.play != null ? Math.max(0, S.play - shown.t0) : 0); }
  updateCursors();
}
// shading of the rest, flight and rating spans, behind the marks of a chart
function bands(sc, top, height) {
  const g = s('g');
  for (const seg of segments(S.rec)) {
    if (seg.t1 < S.view[0] || seg.t0 > S.view[1]) continue;
    const x0 = Math.max(LEFT, sc.x(seg.t0)), x1 = Math.min(LEFT + sc.w, sc.x(seg.t1));
    const chosen = seg.flight && S.flight && seg.flight.id === S.flight.id;
    const alpha = seg.kind === 'flight' ? (seg.flight && seg.flight.status !== 'counted' ? 0.05 : chosen ? 0.15 : 0.09) : seg.kind === 'rest' ? 0.11 : 0.08;
    g.append(s('rect', {x: x0, y: top, width: Math.max(0.5, x1 - x0), height: height, fill: cssVar(SEG_FILL[seg.kind]), 'fill-opacity': alpha}));
  }
  return g;
}
function cursorLines(svg, height) {
  const hover = s('line', {y1: 0, y2: height, stroke: 'var(--ink-2)', 'stroke-width': 1, visibility: 'hidden', 'pointer-events': 'none'});
  const play = s('line', {y1: 0, y2: height, stroke: 'var(--ink)', 'stroke-width': 1.5, visibility: 'hidden', 'pointer-events': 'none'});
  svg.append(play, hover);
  return (which, t) => {
    const line = which === 'hover' ? hover : play;
    const inside = t != null && t >= S.view[0] && t <= S.view[1];
    line.setAttribute('visibility', inside ? 'visible' : 'hidden');
    if (inside) { const x = S.sc.x(t); line.setAttribute('x1', x); line.setAttribute('x2', x); }
  };
}
function visible(ts) {
  let i0 = nearest(ts, S.view[0]), i1 = nearest(ts, S.view[1]);
  return [Math.max(0, i0 - 1), Math.min(ts.length - 1, i1 + 1)];
}
function linePath(ts, vs, i0, i1, X, Y) {
  let d = '', pen = false;
  for (let i = i0; i <= i1; i++) {
    const v = vs[i];
    if (v == null || (i > i0 && ts[i] - ts[i - 1] > 2.5)) pen = false;
    if (v == null) continue;
    d += (pen ? 'L' : 'M') + X(ts[i]).toFixed(1) + ',' + Y(v).toFixed(1);
    pen = true;
  }
  return d;
}
function drawChart(cfg, sig, sc) {
  const ts = sig.t, H = cfg.kind === 'stack' ? 92 : 84, top = 6, ph = H - top - 4;
  const [i0, i1] = visible(ts);
  const svg = s('svg', {width: sc.W, height: H, role: 'img', 'aria-label': cfg.title});
  const clipId = 'clip-' + cfg.id;
  svg.append(s('clipPath', {id: clipId}, s('rect', {x: LEFT, y: 0, width: sc.w, height: H})));
  svg.append(bands(sc, top, ph));
  const plot = s('g', {'clip-path': 'url(#' + clipId + ')'});
  let lo, hi, series, legend = [], readers = [];
  if (cfg.kind === 'stack') {
    lo = 0; hi = 1;
    series = EMOTIONS.map((e, k) => ({key: cfg.prefix + e, name: e, colour: EMOTION_COLOUR[k], d: 2})).filter(x => sig[x.key]);
  } else if (cfg.kind === 'pulse') {
    series = [{key: 'pos_hr', name: 'pulse', colour: 's1', d: 0}];
  } else {
    series = cfg.series.filter(x => sig[x.key]).map(x => Object.assign({colour: 's1', k: 1}, x));
  }
  if (cfg.kind !== 'stack') {
    lo = Infinity; hi = -Infinity;
    for (const x of series) for (const v of sig[x.key]) if (v != null) { const u = v * (x.k || 1); if (u < lo) lo = u; if (u > hi) hi = u; }
    if (cfg.rule === 'gate') { lo = Math.min(lo, DEFS.pulse_snr_gate); hi = Math.max(hi, DEFS.pulse_snr_gate); }
    if (cfg.zero) lo = 0;
    if (cfg.symmetric) { const m = Math.max(Math.abs(lo), Math.abs(hi)); lo = -m; hi = m; }
    if (!(hi > lo)) hi = lo + 1;
    const st = niceStep(hi - lo, 3);
    lo = Math.floor(lo / st + 1e-9) * st; hi = Math.ceil(hi / st - 1e-9) * st;
  }
  const Y = v => top + ph - (v - lo) / (hi - lo) * ph;
  const st = niceStep(hi - lo, 3);
  for (let v = lo; v <= hi + 1e-9; v += st) {
    svg.append(s('line', {x1: LEFT, x2: LEFT + sc.w, y1: Math.round(Y(v)) + 0.5, y2: Math.round(Y(v)) + 0.5, stroke: Math.abs(v) < 1e-9 || v === lo ? 'var(--axis)' : 'var(--grid)'}),
      s('text', {x: LEFT - 6, y: Y(v) + 3.5, 'text-anchor': 'end', text: +v.toFixed(6)}));
  }
  if (cfg.kind === 'stack') {
    // stacked shares; a second without a face breaks the bands
    const base = new Float64Array(i1 - i0 + 1);
    for (const x of series) {
      const vs = sig[x.key];
      let d = '', run = [];
      const flush = () => {
        if (run.length > 1) {
          d += 'M' + run.map(p => p[0].toFixed(1) + ',' + Y(p[2]).toFixed(1)).join('L') + 'L' + run.slice().reverse().map(p => p[0].toFixed(1) + ',' + Y(p[1]).toFixed(1)).join('L') + 'Z';
        }
        run = [];
      };
      for (let i = i0; i <= i1; i++) {
        const v = vs[i];
        if (v == null || (i > i0 && ts[i] - ts[i - 1] > 2.5)) flush();
        if (v == null) continue;
        run.push([sc.x(ts[i]), base[i - i0], base[i - i0] + v]);
        base[i - i0] += v;
      }
      flush();
      plot.append(s('path', {d: d, fill: cssVar(x.colour), stroke: 'var(--surface)', 'stroke-width': 0.5, 'stroke-linejoin': 'round'}));
    }
  } else if (cfg.kind === 'pulse') {
    const hr = sig.pos_hr, snr = sig.pos_snr || [];
    const gate = DEFS.pulse_snr_gate, pass = i => hr[i] != null && snr[i] != null && snr[i] >= gate;
    plot.append(s('path', {d: linePath(ts, hr, i0, i1, sc.x, Y), fill: 'none', stroke: 'var(--muted)', 'stroke-width': 1, 'stroke-linejoin': 'round'}));
    let d = '', dots = '', low = '';
    for (let i = i0; i <= i1; i++) {
      if (hr[i] == null) continue;
      const x = sc.x(ts[i]).toFixed(1), y = Y(hr[i]).toFixed(1);
      if (pass(i)) { d += (i > i0 && pass(i - 1) && ts[i] - ts[i - 1] < 2.5 ? 'L' : 'M') + x + ',' + y; dots += 'M' + x + ',' + y + 'h0'; }
      else low += 'M' + x + ',' + y + 'h0';
    }
    plot.append(s('path', {d: low, fill: 'none', stroke: 'var(--muted)', 'stroke-width': 3, 'stroke-linecap': 'round'}),
      s('path', {d: d, fill: 'none', stroke: 'var(--s1)', 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round'}),
      s('path', {d: dots, fill: 'none', stroke: 'var(--s1)', 'stroke-width': 4, 'stroke-linecap': 'round'}));
  } else {
    if (cfg.rule === 'gate') {
      const y = Math.round(Y(DEFS.pulse_snr_gate)) + 0.5;
      svg.append(s('line', {x1: LEFT, x2: LEFT + sc.w, y1: y, y2: y, stroke: 'var(--ink-2)', 'stroke-width': 1}), s('text', {x: LEFT + 4, y: y - 4, class: 'lab halo', text: 'quality gate ' + DEFS.pulse_snr_gate + ' dB'}));
    }
    for (const x of series) {
      const vs = x.k !== 1 ? sig[x.key].map(v => v == null ? null : v * x.k) : sig[x.key];
      x.values = vs;
      plot.append(s('path', {d: linePath(ts, vs, i0, i1, sc.x, Y), fill: 'none', stroke: cssVar(x.colour), 'stroke-width': series.length > 1 ? 1.5 : 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round'}));
    }
  }
  svg.append(plot);
  const setLine = cursorLines(svg, H);
  // legend that doubles as the readout at the cursor
  const head = h('div', {class: 'chart-head'}, h('span', {class: 'chart-title'}, cfg.title, h('small', {text: cfg.unit})));
  const keys = h('span', {class: 'legend'});
  const value = (x, i) => { const v = i < 0 ? null : (x.values || sig[x.key])[i]; return v == null ? DASH : Number(v).toFixed(x.d); };
  if (cfg.kind === 'pulse') {
    const b = h('b', {text: DASH}), q = h('span', {text: ''});
    keys.append(h('span', {class: 'key'}, h('i', {class: 'line', style: 'border-color:var(--s1)'}), 'passes the quality gate (SNR ≥ ' + DEFS.pulse_snr_gate + ' dB)'),
      h('span', {class: 'key'}, h('i', {class: 'dot', style: 'background:var(--muted)'}), 'below the gate: not a reliable pulse'), h('span', {class: 'key'}, b, q));
    readers.push(i => { const v = i < 0 ? null : sig.pos_hr[i], sn = i < 0 || !sig.pos_snr ? null : sig.pos_snr[i]; b.textContent = v == null ? DASH : v.toFixed(0);
      q.textContent = v == null ? '' : sn == null ? 'no SNR' : (sn >= DEFS.pulse_snr_gate ? 'passes' : 'below the gate') + ' (' + sn.toFixed(2) + ' dB)'; });
  } else {
    for (const x of series) {
      const b = h('b', {text: DASH});
      keys.append(h('span', {class: 'key'}, h('i', {class: cfg.kind === 'stack' ? 'box' : 'line', style: (cfg.kind === 'stack' ? 'background:' : 'border-color:') + cssVar(x.colour)}), series.length > 1 || cfg.kind === 'stack' ? x.name : null, b));
      readers.push(i => { b.textContent = value(x, i); });
    }
  }
  head.append(keys);
  const el = h('div', {class: 'chart'}, head, svg);
  S.charts.push({el: el, setLine: setLine,
    read: t => { const i = t == null ? -1 : nearest(ts, t); const j = i >= 0 && Math.abs(ts[i] - t) <= 1.5 ? i : -1; readers.forEach(r => r(j)); },
    rows: t => { const i = nearest(ts, t); if (i < 0 || Math.abs(ts[i] - t) > 1.5) return [{name: 'no signal at this second', value: ''}];
      if (cfg.kind === 'pulse') { const sn = sig.pos_snr ? sig.pos_snr[i] : null; return [{name: 'pulse, beats/min', value: value(series[0], i), colour: cssVar(sn != null && sn >= DEFS.pulse_snr_gate ? 's1' : 'muted')}, {name: 'SNR, dB', value: sn == null ? DASH : sn.toFixed(2)}, {name: 'quality gate', value: sn == null ? DASH : sn >= DEFS.pulse_snr_gate ? 'passes' : 'below'}]; }
      return series.map(x => ({name: x.name, value: value(x, i), colour: cssVar(x.colour)})); }});
  return el;
}
// events lane: spans with their labels, gates, distraction events, impacts
function drawLane(sc) {
  const rec = S.rec, H = 86;
  const svg = s('svg', {width: sc.W, height: H, role: 'img', 'aria-label': 'Spans and flight events'});
  svg.append(s('clipPath', {id: 'clip-lane'}, s('rect', {x: LEFT, y: 0, width: sc.w, height: H})));
  const g = s('g', {'clip-path': 'url(#clip-lane)'});
  for (const [y, label] of [[14, 'spans'], [40, 'gates'], [58, 'events'], [76, 'impacts']]) {
    svg.append(s('text', {x: LEFT - 6, y: y + 3.5, 'text-anchor': 'end', text: label}));
    if (label !== 'spans') svg.append(s('line', {x1: LEFT, x2: LEFT + sc.w, y1: y + 0.5, y2: y + 0.5, stroke: 'var(--grid)'}));
  }
  for (const seg of segments(rec)) {
    if (seg.t1 < S.view[0] || seg.t0 > S.view[1]) continue;
    const x0 = sc.x(seg.t0) + 1, wd = Math.max(1, sc.x(seg.t1) - sc.x(seg.t0) - 2), dim = seg.flight && seg.flight.status !== 'counted';
    const r = s('rect', {x: x0, y: 4, width: wd, height: 20, rx: 4, fill: dim ? 'var(--s1-light)' : cssVar(SEG_FILL[seg.kind]), style: seg.flight ? 'cursor:pointer' : null});
    if (seg.flight) r.addEventListener('click', e => { e.stopPropagation(); selectFlight(seg.flight.id, true); });
    g.append(r);
    const text = seg.flight ? (seg.flight.number != null ? 'F' + seg.flight.number : 'F') + (seg.flight.level ? ' ' + seg.flight.level : '') + (dim ? ' ' + seg.flight.status : '') : seg.kind;
    const xs = Math.max(x0, LEFT) + 5;
    if (Math.min(x0 + wd, LEFT + sc.w) - xs > text.length * 6.6 + 6) g.append(s('text', {x: xs, y: 18, class: dim ? 'inside-dark' : 'inside', 'pointer-events': 'none', text: text}));
  }
  const inView = t => t >= S.view[0] && t <= S.view[1];
  for (const f of rec.flights) {
    for (const e of f.events) {
      if (!inView(e.t)) continue;
      const x = sc.x(e.t);
      if (e.event === 'gate') {
        const missed = e.result !== 'passed';
        const m = missed ? mark('critical', x, 40, 3.5) : s('line', {x1: x, x2: x, y1: 34, y2: 46, stroke: 'var(--good)', 'stroke-width': 2, 'stroke-linecap': 'round'});
        g.append(tipOn(hit(m, x, 40), 'Gate ' + e.gate + ' ' + (missed ? 'missed' : 'passed') + ' · ' + rel(e.t), [{name: 'distance from the centre', value: ok(e.offset) ? fmt.n(e.offset, 2) + ' m' : 'not crossed'}]));
      } else if (e.event === 'impact') {
        g.append(tipOn(hit(mark('serious', x, 76, 3.5), x, 76), 'Impact · ' + rel(e.t), [{name: 'acceleration', value: fmt.n(e.accel, 0) + ' m/s²'}]));
      }
    }
    for (const d of f.distractions) {
      if (!ok(d.onset) || !inView(d.onset)) continue;
      const x = sc.x(d.onset), state = (OUTCOME[d.outcome] || ['none'])[0];
      if (ok(d.response_time_s)) g.append(s('line', {x1: x, x2: sc.x(d.onset + d.response_time_s), y1: 58, y2: 58, stroke: 'var(--ink-2)', 'stroke-width': 2}));
      g.append(tipOn(hit(mark(state, x, 58, 4), x, 58), (d.kind || 'event') + ' ' + (d.prompt || '') + ' · ' + rel(d.onset), [
        {name: 'outcome', value: (OUTCOME[d.outcome] || ['', d.outcome || 'no result logged'])[1]}, {name: 'reaction', value: ok(d.response_time_s) ? fmt.n(d.response_time_s, 2) + ' s' : DASH},
        {name: 'required', value: d.required || DASH}]));
    }
  }
  svg.append(g);
  const setLine = cursorLines(svg, H);
  const el = h('div', {class: 'lane'}, svg, h('div', {class: 'legend', style: 'padding-left:52px;margin:2px 0 8px'},
    h('span', {class: 'key'}, h('i', {class: 'line', style: 'border-color:var(--good);transform:rotate(90deg);width:10px'}), 'gate passed'), keyMark('critical', 'gate missed'),
    keyMark('good', 'event answered'), keyMark('warning', 'late'), keyMark('serious', 'wrong answer or impact'), keyMark('critical', 'missed'), keyMark('none', 'no result'),
    h('span', {text: 'The line after an event runs to the answer.'})));
  S.charts.push({el: el, setLine: setLine, read: () => {}, rows: () => []});
  return el;
}
function hit(shape, x, y) {            // a hover target larger than the mark
  return s('g', null, s('circle', {cx: x, cy: y, r: 9, fill: 'transparent'}), shape);
}
function drawAxis(sc) {
  const svg = s('svg', {width: sc.W, height: 22});
  const span = S.view[1] - S.view[0], step = timeStep(span, Math.max(4, Math.floor(sc.w / 80)));
  svg.append(s('line', {x1: LEFT, x2: LEFT + sc.w, y1: 0.5, y2: 0.5, stroke: 'var(--axis)'}));
  for (let t = Math.ceil((S.view[0] - S.rec.t0) / step) * step; S.rec.t0 + t <= S.view[1]; t += step) {
    const x = sc.x(S.rec.t0 + t);
    svg.append(s('line', {x1: x, x2: x, y1: 0, y2: 4, stroke: 'var(--axis)'}), s('text', {x: x, y: 16, 'text-anchor': 'middle', text: fmt.ms(t)}));
  }
  return h('div', {class: 'chart'}, svg);
}
function tableView(sig) {
  const box = h('div', {class: 'scroll'});
  const cols = [['pos_hr', 'Pulse', 0], ['pos_snr', 'SNR, dB', 2], ['blink_rate', 'Blinks/min', 1], ['perclos_60s', 'PERCLOS', 3], ['strain', 'Strain', 2], ['head_speed', 'Head, deg/s', 1],
    ['body_motion', 'Body', 2], ['gaze_h', 'Gaze h', 2], ['gaze_v', 'Gaze v', 2], ['gaze_dispersion', 'Gaze disp.', 3], ['face_fraction', 'Face found', 2]].filter(c => sig[c[0]]);
  const top = prefix => i => { let best = null; for (const e of EMOTIONS) { const v = sig[prefix + e] ? sig[prefix + e][i] : null; if (v != null && (!best || v > best[1])) best = [e, v]; } return best ? best[0] + ' ' + best[1].toFixed(2) : DASH; };
  const details = h('details', {class: 'tableview'}, h('summary', {text: 'Table view of the shown time range'}), box);
  details.addEventListener('toggle', () => {
    if (!details.open) return;
    const [i0, i1] = visible(sig.t), every = Math.max(1, Math.ceil((i1 - i0 + 1) / 900));
    const rows = [];
    for (let i = i0; i <= i1; i += every) {
      const seg = segmentAt(S.rec, sig.t[i]);
      rows.push(h('tr', null, h('td', {class: 'n', text: rel(sig.t[i])}), h('td', {text: seg ? seg.label : ''}), cols.map(c => h('td', {class: 'n', text: fmt.n(sig[c[0]][i], c[2])})),
        h('td', {text: sig.pos_snr && sig.pos_snr[i] != null ? (sig.pos_snr[i] >= DEFS.pulse_snr_gate ? 'passes' : 'below') : DASH}), h('td', {text: top('vit_')(i)}), h('td', {text: top('mini_xception_')(i)})));
    }
    put(box, h('table', null, h('thead', null, h('tr', null, h('th', {class: 'n', text: 'Time'}), h('th', {text: 'Span'}), cols.map(c => h('th', {class: 'n', text: c[1]})), h('th', {text: 'Pulse gate'}), h('th', {text: 'ViT, top class'}), h('th', {text: 'mini-Xception, top class'}))), h('tbody', null, rows)),
      every > 1 ? h('p', {class: 'caption', text: 'Every ' + every + 'th second is listed; focus on a flight to list every second.'}) : null);
  });
  return details;
}

// ---------------------------------------------------------------- cursor shared by charts, map, traces, clip
function setHover(t) { S.hover = t; updateCursors(); }
function setPlay(t) { S.play = t; updateCursors(); }
function updateCursors() {
  for (const c of S.charts) { c.setLine('hover', S.hover); c.setLine('play', S.play); }
  const t = S.hover != null ? S.hover : S.play;
  for (const c of S.charts) c.read(t);
  for (const fn of S.onCursor) fn(t, S.play);
  const box = $('readout');
  if (!box) return;
  if (t == null) { put(box, h('span', {class: 'dim', text: 'Move over the charts or play the clip to read the values at a time.'})); return; }
  const seg = segmentAt(S.rec, t), f = seg && seg.flight;
  put(box, h('div', null, h('b', {text: rel(t)}), ' from the start · ' + fmt.clock(t), h('span', {class: 'dim', text: S.hover != null ? ' (pointer)' : ' (clip)'})),
    h('div', {class: 'dim', text: seg ? seg.label + (f && f.level ? ' · ' + f.level : '') + (f && ok(f.armed) ? ' · ' + fmt.ms(t - f.armed) + ' after arming' : '') : 'between the spans'}));
}
function seek(t) {
  const clip = (S.rec.clips || []).find(c => t >= c.t0 && t <= c.t0 + c.seconds);
  if (clip) player.show(clip, t - clip.t0);
  else { player.pause(); player.note('No clip covers ' + rel(t) + ' (clips exist for the rest and the flights).'); }
  setPlay(t);
}

// ---------------------------------------------------------------- face clip player (MP4, or JPEG frames)
const player = {
  clip: null, playing: false, frame: 0, started: 0, base: 0, images: {},
  panel() {
    const clips = S.rec.clips || [];
    if (!clips.length) {
      this.video = this.msg = this.button = this.range = null;
      return h('div', {class: 'clip'}, h('h3', {text: 'Face preview'}), h('p', {class: 'empty', text: S.rec.clip_note || 'No clips for this recording.'}));
    }
    this.video = h('video', {muted: true, playsinline: true, preload: 'auto'});
    this.video.muted = true;
    this.image = h('img', {alt: 'face clip', style: 'display:none'});
    this.msg = h('div', {class: 'msg'});
    this.button = h('button', {text: 'Play', onclick: () => this.toggle()});
    this.range = h('input', {type: 'range', min: 0, max: 1, step: 0.1, value: 0, 'aria-label': 'Position in the clip'});
    this.label = h('span', {class: 'time', text: '0:00 / 0:00'});
    this.speed = h('select', {'aria-label': 'Speed'}, [0.5, 1, 2, 4].map(v => h('option', {value: v, selected: v === 1, text: v + '×'})));
    this.caption = h('div', {class: 'caption'});
    this.range.addEventListener('input', () => { this.pause(); this.seek(+this.range.value); });
    this.speed.addEventListener('change', () => { this.video.playbackRate = +this.speed.value; this.rebase(); });
    this.video.addEventListener('ended', () => this.pause());
    this.video.addEventListener('seeked', () => this.tick(false));
    this.video.addEventListener('error', () => { if (this.clip && this.clip.kind === 'mp4') this.note('The browser cannot play ' + this.clip.file + '.'); });
    const chips = h('div', {class: 'chips'}, clips.map(c => h('button', {text: c.label, 'data-name': c.name, onclick: () => { this.show(c, 0); setPlay(c.t0); }})));
    this.chips = chips;
    const el = h('div', {class: 'clip'}, h('h3', {text: 'Face preview'}), h('div', {class: 'screen'}, this.video, this.image, this.msg),
      h('div', {class: 'controls'}, this.button, this.range, this.label, this.speed), this.caption, chips);
    this.note('Choose a clip below or click on the charts.');
    return el;
  },
  note(text) { if (this.msg) { this.msg.textContent = text; this.msg.style.display = text ? 'flex' : 'none'; } },
  show(clip, at) {
    if (!this.video) return;
    const same = this.clip === clip;
    this.pause();
    this.clip = clip;
    this.note('');
    for (const b of this.chips.children) b.setAttribute('aria-pressed', String(b.dataset.name === clip.name));
    this.range.max = clip.seconds;
    this.caption.textContent = clip.label + ' · ' + fmt.clock(clip.t0) + ' · ' + fmt.dur(clip.seconds) + ' at ' + clip.fps + ' frames/s, ' + fmt.bytes(clip.size) + (clip.mesh ? ' · face mesh from mesh.npy drawn on' : ' · no face mesh (not extracted)');
    const mp4 = clip.kind === 'mp4';
    this.video.style.display = mp4 ? 'block' : 'none';
    this.image.style.display = mp4 ? 'none' : 'block';
    if (mp4 && !same) {
      this.video.src = clip.file;
      this.video.playbackRate = +this.speed.value;
      this.video.addEventListener('loadedmetadata', () => { this.video.currentTime = Math.min(at, clip.seconds); }, {once: true});
    } else this.seek(at);
    this.paint(at);
  },
  time() { return !this.clip ? 0 : this.clip.kind === 'mp4' ? this.video.currentTime : this.frame / this.clip.fps; },
  seek(sec) {
    const c = this.clip;
    if (!c) return;
    sec = Math.max(0, Math.min(c.seconds, sec));
    if (c.kind === 'mp4') { try { this.video.currentTime = sec; } catch (e) { /* not loaded yet */ } }
    else { this.frame = Math.min(c.frames - 1, Math.round(sec * c.fps)); this.image.src = c.file + '/' + String(this.frame).padStart(5, '0') + '.jpg'; }
    this.paint(sec);
    setPlay(c.t0 + sec);
  },
  paint(sec) { this.range.value = sec; this.label.textContent = fmt.ms(sec) + ' / ' + fmt.ms(this.clip.seconds); },
  rebase() { this.started = performance.now(); this.base = this.time(); },
  toggle() { if (this.playing) this.pause(); else this.play(); },
  play() {
    const c = this.clip;
    if (!c) return;
    if (this.time() >= c.seconds - 0.15) this.seek(0);
    this.playing = true;
    this.button.textContent = 'Pause';
    this.rebase();
    if (c.kind === 'mp4') { const p = this.video.play(); if (p && p.catch) p.catch(() => this.pause()); }
    const loop = () => { if (!this.playing) return; this.tick(true); requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
  },
  pause() { this.playing = false; if (this.button) this.button.textContent = 'Play'; if (this.video && !this.video.paused) this.video.pause(); },
  stop() { this.pause(); this.clip = null; },
  tick(running) {
    const c = this.clip;
    if (!c) return;
    if (c.kind !== 'mp4' && running) {
      const sec = this.base + (performance.now() - this.started) / 1000 * +this.speed.value;
      if (sec >= c.seconds) { this.seek(c.seconds); this.pause(); return; }
      const k = Math.round(sec * c.fps);
      if (k !== this.frame) { this.frame = k; this.image.src = c.file + '/' + String(k).padStart(5, '0') + '.jpg'; }
    }
    const sec = this.time();
    this.paint(sec);
    setPlay(c.t0 + sec);
  },
};

// ---------------------------------------------------------------- flight: map and events
function renderFlight() {
  const rec = S.rec, f = S.flight, box = $('flight'), ctl = $('controls');
  if (!f) { put(box, h('h2', {text: 'Flight'}), h('p', {class: 'empty', text: 'No flight to show.'})); put(ctl, h('h2', {text: 'Controls'}), h('p', {class: 'empty', text: 'No flight to show.'})); return; }
  const map = h('div', {class: 'map'});
  put(box, 
    h('h2', {text: flightLabel(f, true)}),
    h('p', {class: 'sub', text: 'Folder ' + f.id + ' · started ' + fmt.clock(f.armed || f.span[0]) + (f.reason ? ' · ' + f.reason : '') + (f.missing.length ? ' · ' + f.missing.join('; ') : '')}),
    h('div', {class: 'detail'}, h('div', null, h('h3', {text: 'Course and track, seen from above (north up)'}), map), h('div', null, h('h3', {text: 'Events of the flight'}), eventsTable(f))));
  drawMap(map, rec, f);
  renderControls(ctl, f);
}
function drawMap(box, rec, f) {
  const course = f.course_key ? rec.courses[f.course_key] : null, tr = f.track;
  if (!course && !tr) { put(box, h('p', {class: 'empty', text: 'No telemetry and no course to draw. ' + (f.course_note || '')})); return; }
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  const grow = (x, y, m) => { x0 = Math.min(x0, x - m); x1 = Math.max(x1, x + m); y0 = Math.min(y0, y - m); y1 = Math.max(y1, y + m); };
  grow(0, 0, 4);
  if (course) {
    course.gates.forEach(g => grow(g.x, g.y, 4));
    course.buildings.forEach(b => { grow(b.x, b.y, 1); grow(b.x + b.w, b.y + b.h, 1); });
    grow(course.delivery.xy[0], course.delivery.xy[1], course.delivery.r + 1);
    grow(course.landing.xy[0], course.landing.xy[1], 4);
  }
  let clipped = false;
  if (tr) {
    const cap = course ? [x0 - 40, x1 + 40, y0 - 40, y1 + 40] : null;
    for (let i = 0; i < tr.x.length; i++) {
      if (cap && (tr.x[i] < cap[0] || tr.x[i] > cap[1] || tr.y[i] < cap[2] || tr.y[i] > cap[3])) { clipped = true; continue; }
      grow(tr.x[i], tr.y[i], 3);
    }
  }
  const W = Math.min(box.clientWidth || 520, 620), k = Math.min(W / (x1 - x0), 660 / (y1 - y0)), H = Math.ceil((y1 - y0) * k);
  const X = x => (x - x0) * k + (W - (x1 - x0) * k) / 2, Y = y => (y1 - y) * k;
  const svg = s('svg', {width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: 'img', 'aria-label': 'Top view of the course with the flown track'});
  const results = {};
  for (const e of f.events) if (e.event === 'gate') results[e.gate] = e;
  const total = f.summary && ok(f.summary.gates_total) ? f.summary.gates_total : null;
  if (course) {
    // the hill route: each hill as its foot circle, under everything else
    for (const hill of course.hills || []) svg.append(tipOn(s('circle', {cx: X(hill.x), cy: Y(hill.y), r: hill.r * k, fill: 'rgba(0,0,0,0.035)', stroke: 'var(--grid)', 'stroke-dasharray': '3 3'}), 'Hill', [{name: 'height', value: fmt.n(hill.h, 1) + ' m'}, {name: 'across', value: fmt.n(2 * hill.r, 0) + ' m'}]));
    svg.append(s('path', {d: 'M' + course.route.map(p => X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join('L'), fill: 'none', stroke: 'var(--grid)', 'stroke-width': 6, 'stroke-linejoin': 'round', 'stroke-linecap': 'round'}));
    for (const b of course.buildings) {
      svg.append(s('rect', {x: X(b.x), y: Y(b.y + b.h), width: b.w * k, height: b.h * k, fill: '#dedede', rx: 2}));
      if (b.name === 'barn') svg.append(s('text', {x: X(b.x + b.w) + 4, y: Y(b.y + b.h / 2) + 4, text: 'barn'}));
    }
    for (const b of course.shapes || []) {
      if (b.r) svg.append(s('circle', {cx: X(b.x), cy: Y(b.y), r: Math.max(2, b.r * k), fill: '#dedede'}));
      else svg.append(s('polygon', {points: b.points.map(p => X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join(' '), fill: '#dedede'}));
    }
    // the sign route: each road sign as a small square, coloured by how it was settled
    const signResults = {};
    for (const e of f.events) if (e.event === 'sign') signResults[e.sign] = e;
    for (const sg of course.signs || []) {
      const e = signResults[sg.n];
      const colour = !e ? 'var(--axis)' : e.result === 'passed' ? 'var(--good)' : 'var(--critical)';
      svg.append(tipOn(s('rect', {x: X(sg.x) - 4, y: Y(sg.y) - 4, width: 8, height: 8, fill: colour, stroke: 'var(--surface)'}), 'Sign ' + sg.n + ' · pass on the ' + sg.side + (e ? ' · ' + e.result.replace('_', ' ') : ' · not reached'),
        e && ok(e.offset) ? [{name: 'to the side of the sign', value: fmt.n(Math.abs(e.offset), 2) + ' m on its ' + (e.offset > 0 ? 'left' : 'right')}, {name: 'height above the ground', value: fmt.n(e.height, 1) + ' m'}] : []));
    }
    const sheds = course.buildings.filter(b => b.name === 'shed');
    if (sheds.length) { const b = sheds.reduce((a, c) => c.x < a.x ? c : a); svg.append(s('text', {x: X(b.x) - 4, y: Y(b.y + b.h / 2) + 4, 'text-anchor': 'end', text: 'alley'})); }
    for (const p of course.poles) svg.append(s('circle', {cx: X(p[0]), cy: Y(p[1]), r: 2.5, fill: 'var(--ink-2)'}));
    if (course.poles.length) svg.append(s('text', {x: X(Math.max(...course.poles.map(p => p[0]))) + 7, y: Y(course.poles[0][1]) + 4, text: 'slalom'}));
    const d = course.delivery, l = course.landing;
    svg.append(s('circle', {cx: X(d.xy[0]), cy: Y(d.xy[1]), r: d.r * k, fill: 'rgba(0,0,0,0.03)', stroke: 'var(--axis)'}), s('text', {x: X(d.xy[0]), y: Y(d.xy[1]) - d.r * k - 4, 'text-anchor': 'middle', text: 'delivery yard'}),
      s('circle', {cx: X(l.xy[0]), cy: Y(l.xy[1]), r: Math.max(5, l.r * k), fill: 'var(--surface)', stroke: 'var(--ink-2)'}), s('text', {x: X(l.xy[0]), y: Y(l.xy[1]) + 3.5, 'text-anchor': 'middle', class: 'lab', text: 'H'}),
      s('rect', {x: X(0) - 4, y: Y(0) - 4, width: 8, height: 8, fill: 'var(--surface)', stroke: 'var(--ink-2)'}), s('text', {x: X(0), y: Y(0) + 16, 'text-anchor': 'middle', text: 'start'}));
    for (const g of course.gates) {
      const e = results[g.n], out = total != null && g.n > total;
      const half = Math.max(course.opening / 2 * k, 6), nx = -Math.sin(g.yaw), ny = Math.cos(g.yaw);
      const colour = out ? 'var(--grid)' : !e ? 'var(--axis)' : e.result === 'passed' ? 'var(--good)' : 'var(--critical)';
      const cx = X(g.x), cy = Y(g.y);
      const line = s('line', {x1: cx - nx * half, y1: cy + ny * half, x2: cx + nx * half, y2: cy - ny * half, stroke: colour, 'stroke-width': 4, 'stroke-linecap': 'round'});
      svg.append(tipOn(s('g', null, s('circle', {cx: cx, cy: cy, r: 12, fill: 'transparent'}), line), 'Gate ' + g.n + (out ? ' · not part of this flight' : !e ? ' · not reached' : ' · ' + e.result),
        e ? [{name: 'distance from the centre', value: ok(e.offset) ? fmt.n(e.offset, 2) + ' m' : 'not crossed'}, {name: 'height of the gate', value: fmt.n(g.z, 1) + ' m'}] : [{name: 'height of the gate', value: fmt.n(g.z, 1) + ' m'}]));
      svg.append(s('text', {x: cx + nx * (half + 9), y: cy - ny * (half + 9) + 4, 'text-anchor': 'middle', class: 'lab', text: g.n + (e && e.result !== 'passed' && !out ? ' ✕' : '')}));
    }
  }
  let dot = null, pts = [];
  if (tr) {
    let d = '', pen = false;
    for (let i = 0; i < tr.t.length; i++) {
      if (i && tr.t[i] - tr.t[i - 1] > 2) pen = false;
      d += (pen ? 'L' : 'M') + X(tr.x[i]).toFixed(1) + ',' + Y(tr.y[i]).toFixed(1);
      pen = true;
      pts.push([X(tr.x[i]), Y(tr.y[i])]);
    }
    svg.append(s('path', {d: d, fill: 'none', stroke: 'var(--s1)', 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round'}));
  }
  for (const e of f.events) {
    if (e.event === 'impact' && ok(e.x)) svg.append(tipOn(hit(mark('serious', X(e.x), Y(e.y), 4), X(e.x), Y(e.y)), 'Impact · ' + rel(e.t), [{name: 'acceleration', value: fmt.n(e.accel, 0) + ' m/s²'}]));
  }
  for (const dd of f.distractions) {
    if (!ok(dd.x)) continue;
    const o = OUTCOME[dd.outcome] || ['none', dd.outcome || 'no result logged'];
    svg.append(tipOn(hit(mark(o[0], X(dd.x), Y(dd.y), 4.5), X(dd.x), Y(dd.y)), (dd.kind || 'event') + ' ' + (dd.prompt || ''), [{name: 'outcome', value: o[1]}, {name: 'reaction', value: ok(dd.response_time_s) ? fmt.n(dd.response_time_s, 2) + ' s' : DASH}]),
      s('text', {x: X(dd.x) + 8, y: Y(dd.y) - 6, class: 'lab', text: dd.kind || ''}));
  }
  if (tr) {
    dot = s('circle', {r: 5, fill: 'var(--ink)', stroke: 'var(--surface)', 'stroke-width': 2, visibility: 'hidden', 'pointer-events': 'none'});
    svg.append(dot);
    S.onCursor.push(t => {
      const i = t == null ? -1 : nearest(tr.t, t), on = i >= 0 && Math.abs(tr.t[i] - t) < 1.5;
      dot.setAttribute('visibility', on ? 'visible' : 'hidden');
      if (on) { dot.setAttribute('cx', pts[i][0]); dot.setAttribute('cy', pts[i][1]); }
    });
    const near = e => { const r = svg.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top; let best = -1, bd = 30 * 30;
      for (let i = 0; i < pts.length; i++) { const q = (pts[i][0] - px) ** 2 + (pts[i][1] - py) ** 2; if (q < bd) { bd = q; best = i; } } return best; };
    svg.addEventListener('pointermove', e => { const i = near(e); if (i < 0) { setHover(null); hideTip(); return; } setHover(tr.t[i]);
      showTip(e, rel(tr.t[i]) + (ok(f.armed) ? ' · ' + fmt.ms(tr.t[i] - f.armed) + ' after arming' : ''), [{name: 'height', value: tr.z ? fmt.n(tr.z[i], 1) + ' m' : DASH}, {name: 'speed', value: tr.speed ? fmt.n(tr.speed[i], 1) + ' m/s' : DASH}]); });
    svg.addEventListener('pointerleave', () => { setHover(null); hideTip(); });
    svg.addEventListener('click', e => { const i = near(e); if (i >= 0) seek(tr.t[i]); });
  }
  put(box, svg, h('div', {class: 'legend', style: 'margin-top:6px'}, keyItem('line', 'var(--s1)', 'flown track'), keyItem('line', 'var(--good)', 'gate passed'), keyItem('line', 'var(--critical)', 'gate missed (✕)'), keyItem('line', 'var(--axis)', 'gate not reached'),
    keyMark('serious', 'impact'), keyMark('good', 'event answered'), keyMark('warning', 'late'), keyMark('critical', 'missed'), keyItem('dot', 'var(--ink)', 'position at the cursor')),
    f.course_note ? h('p', {class: 'caption', text: 'Note: ' + f.course_note + '.'}) : null,
    clipped ? h('p', {class: 'caption', text: 'Part of the track lies more than 40 m outside the course and is not drawn.'}) : null,
    !tr ? h('p', {class: 'caption', text: 'No telemetry in this attempt: only the course is drawn.'}) : null,
    h('p', {class: 'caption', text: 'Move over the track to read height and speed; click to move the clip and the charts there. An event sits where it started.'}));
}
function eventsTable(f) {
  const rows = [];
  for (const d of f.distractions) rows.push({t: d.onset, name: (d.kind || 'event') + ' ' + (d.prompt || '') + (d.variant ? ' (' + d.variant + ')' : ''),
    detail: [d.required ? 'required: ' + d.required : null, d.response_value ? 'answer: ' + d.response_value : null, d.hint ? 'with a hint' : null, d.consequence ? 'had a consequence' : null].filter(Boolean).join('; '),
    outcome: OUTCOME[d.outcome] || ['none', d.outcome || 'no result logged'], rt: d.response_time_s});
  for (const e of f.events) {
    const r = {t: e.t, minor: true, name: e.event, detail: ''};
    if (e.event === 'distraction' || e.event === 'distraction_start') continue;
    if (e.event === 'gate') Object.assign(r, {minor: false, name: 'Gate ' + e.gate, detail: ok(e.offset) ? fmt.n(e.offset, 2) + ' m from the centre' : 'not crossed', outcome: e.result === 'passed' ? ['good', 'passed'] : ['critical', 'missed']});
    else if (e.event === 'impact') Object.assign(r, {minor: false, name: 'Impact', detail: fmt.n(e.accel, 0) + ' m/s²', outcome: ['serious', 'impact']});
    else if (e.event === 'upset') Object.assign(r, {minor: false, name: 'Upset', detail: 'tilt ' + fmt.n(e.tilt, 0) + '°', outcome: ['serious', 'out of control']});
    else if (e.event === 'upset_recovered') r.name = 'upset recovered';
    else if (e.event === 'touchdown') Object.assign(r, {name: 'touchdown', detail: ok(e.drop_distance) ? fmt.n(e.drop_distance, 1) + ' m from the drop pad' : ''});
    else if (e.event === 'delivered') Object.assign(r, {minor: false, name: 'Delivered', detail: ok(e.drop_distance) ? fmt.n(e.drop_distance, 2) + ' m from the drop pad' : '', outcome: ['good', 'done']});
    else if (e.event === 'consequence') Object.assign(r, {minor: false, name: 'Consequence', detail: [e.kind, e.effect].filter(Boolean).join(': ')});
    else if (e.event === 'false_response') Object.assign(r, {minor: false, name: 'Response without an event', detail: e.action || ''});
    else if (e.event === 'radio_call') Object.assign(r, {name: 'radio', detail: [e.sender, e.text].filter(Boolean).join(': ')});
    else if (e.event === 'input') Object.assign(r, {name: 'input device', detail: e.device || ''});
    else if (e.event === 'view') Object.assign(r, {name: 'view', detail: e.view || ''});
    else if (e.event === 'fullscreen') Object.assign(r, {name: 'full screen', detail: e.on ? 'on' : 'off'});
    else if (e.event === 'sim_error') Object.assign(r, {minor: false, name: 'Simulator error', outcome: ['critical', 'physics failed']});
    else if (e.event === 'restart_requested') Object.assign(r, {minor: false, name: 'Restart requested'});
    rows.push(r);
  }
  rows.sort((a, b) => a.t - b.t);
  if (!rows.length) return h('p', {class: 'empty', text: 'No events.jsonl in this flight folder.'});
  const T = t => ok(f.armed) ? (t < f.armed ? '−' + fmt.ms(f.armed - t) : fmt.ms(t - f.armed)) : fmt.clock(t);
  return h('div', {class: 'events'}, h('table', null,
    h('thead', null, h('tr', null, h('th', {class: 'n', text: ok(f.armed) ? 'After arming' : 'Time', title: 'min:s'}), h('th', {text: 'Event'}), h('th', {text: 'Detail'}), h('th', {text: 'Outcome'}), h('th', {class: 'n', text: 'Reaction, s'}))),
    h('tbody', null, rows.map(r => h('tr', {class: 'pick' + (r.minor ? ' minor' : ''), title: fmt.clock(r.t) + ', ' + rel(r.t) + ' from the start of the recording', onclick: () => seek(r.t)},
      h('td', {class: 'n', text: T(r.t)}), h('td', {text: r.name}), h('td', {text: r.detail || ''}), h('td', null, r.outcome ? status(r.outcome[0], r.outcome[1]) : ''), h('td', {class: 'n', text: ok(r.rt) ? fmt.n(r.rt, 2) : ''}))))));
}

// ---------------------------------------------------------------- controls
function renderControls(box, f) {
  const st = f.sticks, kids = [h('h2', {text: 'Controls · ' + flightLabel(f)})];
  const AX = {pitch: 'Pitch (forward / back)', roll: 'Roll (right / left)', climb: 'Climb (up / down)', yaw: 'Yaw (turn)'};
  if (!st) kids.push(h('p', {class: 'empty', text: 'No stick data: this attempt has no telemetry.'}));
  else {
    const off = a => a.hist.filter((v, i) => i !== (a.hist.length - 1) / 2);
    const top = Math.max(1e-6, ...Object.values(st.axes).map(a => Math.max(...off(a))));
    const topPct = (top * 100).toFixed(top < 0.1 ? 1 : 0);
    kids.push(h('p', {class: 'sub', text: 'Sticks over the ' + fmt.dur(st.seconds) + ' of armed time, each from −1 to 1. At rest: within ' + DEFS.rest_deflection + ' of the centre; full: beyond ' + DEFS.full_deflection + '; a reversal: the stick turns back by at least ' + DEFS.reversal_gap + '. In the small bar charts the tallest bar is ' + topPct + '% of the time and the grey band in the middle is the stick at rest.'}),
      h('div', {class: 'scroll'}, h('table', {class: 'sticks'},
        h('thead', null, h('tr', null, h('th', {text: 'Axis'}), h('th', {class: 'n', text: 'Mean deflection'}), h('th', {class: 'n', text: 'At rest'}), h('th', {class: 'n', text: 'At full'}), h('th', {class: 'n', text: 'Reversals/min'}),
          h('th', {text: 'Time by position when deflected', title: 'share of the armed time in each of 21 position bands; the grey band in the middle is the stick at rest, see the column At rest'}), h('th', {text: 'Trace over the flight'}))),
        h('tbody', null, Object.keys(st.axes).map(name => { const a = st.axes[name]; return h('tr', null, h('td', {text: AX[name] || name}), h('td', {class: 'n', text: fmt.n(a.mean_abs, 2)}), h('td', {class: 'n', text: fmt.pct(a.rest_share)}),
          h('td', {class: 'n', text: fmt.pct(a.full_share)}), h('td', {class: 'n', text: fmt.n(a.reversals_per_min, 1)}), h('td', null, histogram(a.hist, top)), h('td', null, trace(st.t, a.trace, f))); })))));
  }
  const b = f.buttons || {rows: []};
  const max = Math.max(1, ...b.rows.map(r => r.count));
  kids.push(h('div', {class: 'cols'},
    h('div', null, h('h3', {text: b.source === 'button' ? 'Buttons and keys pressed' : 'Actions used'}),
      h('p', {class: 'caption', text: b.source === 'button' ? 'Every press from the button log of the flight (pad: gamepad, keys: keyboard).' : 'This flight has no button log (an older recording): counted from the mapped actions that other events show, so stick keys and unmapped buttons are not included.'}),
      b.rows.length ? h('div', {class: 'bars'}, b.rows.map(r => [h('span', {text: (r.device !== 'action' ? r.device + ' ' : '') + r.name}),
        h('div', {class: 'track'}, tipOn(h('div', {class: 'fill', style: 'width:' + (r.count / max * 100) + '%'}), (r.device !== 'action' ? r.device + ' ' : '') + r.name, [{name: 'presses', value: String(r.count)}].concat(r.detail ? [{name: 'of them', value: r.detail}] : []))),
        h('span', {class: 'cnt'}, String(r.count), r.detail ? h('span', {class: 'dim', text: ' · ' + r.detail}) : null)])) : h('p', {class: 'empty', text: 'Nothing pressed, or nothing logged.'})),
    h('div', null, h('h3', {text: 'Input device'}),
      f.devices.length ? h('table', null, h('tbody', null, f.devices.map((d, i) => h('tr', null, h('td', {class: 'n', text: ok(f.armed) ? (d.t < f.armed ? '−' + fmt.ms(f.armed - d.t) : fmt.ms(d.t - f.armed)) : fmt.clock(d.t)}), h('td', {text: d.device || '?'}), h('td', {class: 'dim', text: i ? 'changed during the flight' : 'at the start'})))))
        : h('p', {class: 'empty', text: 'No input event in this flight (an older recording).'}),
      f.devices.length ? h('p', {class: 'caption', text: 'Time after arming, min:s.'}) : null)));
  put(box, ...kids);
}
function histogram(hist, top) {
  // the middle bin is the stick at rest (its share is in the table); it is left out of the bars
  // so that the deflected positions can be read on one scale for the four axes
  const w = 8, H = 40, n = hist.length, W = n * w, mid = (n - 1) / 2;
  const svg = s('svg', {width: W, height: H + 12, role: 'img', 'aria-label': 'Share of time by stick position'});
  svg.append(s('line', {x1: 0, x2: W, y1: H + 0.5, y2: H + 0.5, stroke: 'var(--axis)'}));
  hist.forEach((v, i) => {
    const a = -1 + 2 * i / n, b = -1 + 2 * (i + 1) / n;
    let shape = null;
    if (i === mid) shape = s('rect', {x: i * w + 1, y: 0, width: w - 2, height: H, fill: 'var(--wash)'});
    else if (v / top * (H - 2) >= 0.75) { const bh = Math.max(2, v / top * (H - 2)); shape = s('path', {d: `M${i * w + 1},${H}v${-(bh - 2)}q0,-2 2,-2h${w - 6}q2,0 2,2v${bh - 2}Z`, fill: 'var(--s1)'}); }
    svg.append(tipOn(s('g', null, s('rect', {x: i * w, y: 0, width: w, height: H, fill: 'transparent'}), shape), 'Stick between ' + a.toFixed(2) + ' and ' + b.toFixed(2) + (i === mid ? ' (at rest, not drawn to scale)' : ''), [{name: 'share of the time', value: (v * 100).toFixed(1) + '%'}]));
  });
  svg.append(s('text', {x: 0, y: H + 11, text: '−' + '1'}), s('text', {x: W / 2, y: H + 11, 'text-anchor': 'middle', text: '0'}), s('text', {x: W, y: H + 11, 'text-anchor': 'end', text: '1'}));
  return svg;
}
function trace(ts, vs, f) {
  const W = 380, H = 44, t0 = ts[0], t1 = ts[ts.length - 1], X = t => (t - t0) / Math.max(1e-9, t1 - t0) * W, Y = v => H / 2 - v * (H / 2 - 2);
  const svg = s('svg', {width: W, height: H + 12, role: 'img', 'aria-label': 'Stick position over the flight', style: 'cursor:crosshair'});
  svg.append(s('line', {x1: 0, x2: W, y1: H / 2 + 0.5, y2: H / 2 + 0.5, stroke: 'var(--axis)'}), s('path', {d: linePath(ts, vs, 0, ts.length - 1, X, Y), fill: 'none', stroke: 'var(--s1)', 'stroke-width': 1.25, 'stroke-linejoin': 'round'}));
  const line = s('line', {y1: 0, y2: H, stroke: 'var(--ink)', 'stroke-width': 1, visibility: 'hidden'});
  svg.append(line, s('text', {x: 0, y: H + 11, text: ok(f.armed) ? fmt.ms(t0 - f.armed) : '0:00'}), s('text', {x: W, y: H + 11, 'text-anchor': 'end', text: fmt.ms(t1 - (ok(f.armed) ? f.armed : t0))}));
  S.onCursor.push(t => { const on = t != null && t >= t0 && t <= t1; line.setAttribute('visibility', on ? 'visible' : 'hidden'); if (on) { line.setAttribute('x1', X(t)); line.setAttribute('x2', X(t)); } });
  const at = e => t0 + (e.clientX - svg.getBoundingClientRect().left) / W * (t1 - t0);
  svg.addEventListener('pointermove', e => { const t = at(e), i = nearest(ts, t); setHover(ts[i]); showTip(e, fmt.ms(ts[i] - (ok(f.armed) ? f.armed : t0)) + ' after arming', [{name: 'stick', value: vs[i] == null ? DASH : vs[i].toFixed(2), colour: 'var(--s1)'}]); });
  svg.addEventListener('pointerleave', () => { setHover(null); hideTip(); });
  svg.addEventListener('click', e => seek(at(e)));
  return svg;
}

// ---------------------------------------------------------------- footer and start
function renderFooter() {
  put($('footer'), h('p', {text: 'How the numbers are made'}), h('ul', null,
    h('li', {text: 'Flight measures and ratings are read as written by the recording side (summary.json, ratings.json, events.jsonl); a dash means the value is not in the files.'}),
    h('li', {text: 'Pulse per flight: POS over 15 s windows; a window passes the quality gate at SNR ≥ ' + DEFS.pulse_snr_gate + ' dB, and a pulse is given (the median of the passing windows) only when at least ' + fmt.pct(DEFS.pulse_min_share) + ' of the windows pass. The pulse chart shows the 10 s windows of every second with the same SNR threshold.'}),
    h('li', {text: 'Blink rate: blinks in a ' + DEFS.blink_window + ' s window centred on the second, scaled to a minute. PERCLOS: share of the last 60 s with the eyes closed.'}),
    h('li', {text: 'Clip time is recording time: every clip frame is the video frame nearest to its time in the frame list.'}),
    h('li', {text: 'Generated ' + fmt.date(INDEX.generated) + ' ' + fmt.clock(INDEX.generated) + ' from ' + (INDEX.folder || '') + ' with python -m opstate.report.'})));
}
R.state = () => ({rec: S.rec && S.rec.id, flight: S.flight && S.flight.id, play: S.play, hover: S.hover, clip: player.clip && player.clip.name,
  video: player.video ? {readyState: player.video.readyState, error: player.video.error ? player.video.error.code : null, currentTime: player.video.currentTime, duration: player.video.duration, width: player.video.videoWidth, paused: player.video.paused} : null});
R.player = player;
R.seek = seek;
const hash = {};
location.hash.slice(1).split('&').forEach(p => { const i = p.indexOf('='); if (i > 0) hash[p.slice(0, i)] = decodeURIComponent(p.slice(i + 1)); });
renderRecordings();
if (INDEX.recordings.length) selectRecording(hash.rec, hash.flight, hash.zoom === '1');
let resizeTimer = null;
window.addEventListener('resize', () => { clearTimeout(resizeTimer); resizeTimer = setTimeout(() => { if (S.rec) { player.pause(); drawTimeline(); renderSignals(); renderFlight(); } }, 200); });
})();
