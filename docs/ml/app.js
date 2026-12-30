import {
  cleanSeq, seqFeatures, chemFeatures, parseDose, parseDurationDays,
  setCategorical, predict, domainCheck, rawScore,
} from './engine.js';

const $ = id => document.getElementById(id);
const fmt = (v, d = 3) => (v == null || !Number.isFinite(+v)) ? '--' : (+v).toFixed(d);
const pct = v => (v == null || !Number.isFinite(+v)) ? '--' : (100 * v).toFixed(0) + '%';

let BUNDLE = null, REPORT = null, SELFTEST = null;

/* ------------------------------------------------------------ bootstrap */

/* Data comes either from sibling .json files (served over http) or from
 * <script type="application/json"> blocks embedded in the page. The embedded
 * form is what makes the standalone build work when opened straight off disk:
 * a file:// page may not fetch its own neighbours, nor import ES modules. */
function loadJSON(name) {
  const el = document.getElementById('data-' + name);
  if (el) {
    try {
      return Promise.resolve(JSON.parse(el.textContent));
    } catch (e) {
      return Promise.reject(new Error(`embedded ${name}.json is not valid JSON: ${e.message}`));
    }
  }
  return fetch(name + '.json').then(x => {
    if (!x.ok) throw new Error(`${name}.json returned HTTP ${x.status}`);
    return x.json();
  });
}

async function boot() {
  const [b, r, s] = await Promise.all([
    loadJSON('model'),
    loadJSON('report'),
    loadJSON('selftest').catch(() => null),
  ]);
  BUNDLE = b; REPORT = r; SELFTEST = s;

  runSelfTest();
  renderProvenance();
  renderTiles();
  buildForm();
  renderDatasetClaim();
  renderPlain();
  renderComparison();
  renderValidation();
  renderLimits();
  initRouting();

  $('form').addEventListener('submit', e => { e.preventDefault(); run(); });
  // Re-score on every change. Without this the page only updated on submit, so
  // changing a dropdown appeared to do nothing at all.
  $('form').addEventListener('change', () => run());
  let t = null;
  $('form').addEventListener('input', e => {
    if (e.target.id === 'seq') seqInfo();
    clearTimeout(t);
    t = setTimeout(run, 180);
  });
  seqInfo();
}

/* ---------------------------------------------------------------- routing */

const VIEWS = ['predict', 'evidence'];

function showView(name) {
  const v = VIEWS.includes(name) ? name : 'predict';
  for (const n of VIEWS) {
    const el = $('view-' + n);
    if (el) el.hidden = (n !== v);
    const tab = $('nav-' + n);
    if (tab) {
      if (n === v) tab.setAttribute('aria-current', 'page');
      else tab.removeAttribute('aria-current');
    }
  }
  return v;
}

function initRouting() {
  const fromHash = () => showView((location.hash || '').replace(/^#/, ''));
  fromHash();
  addEventListener('hashchange', () => {
    fromHash();
    // a tab press should start at the top of the view, not wherever the
    // previous one was scrolled to
    window.scrollTo({ top: 0, behavior: 'auto' });
  });
}

/* --------------------------------------------------------- integrity check */

function runSelfTest() {
  const el = $('selftest');
  if (!SELFTEST) {
    el.className = 'badge';
    el.innerHTML = '<span class="dot"></span>no reference fixtures shipped';
    return;
  }
  const tol = SELFTEST.tolerance ?? 1e-7;
  let worstInf = 0, worstFeat = 0, nInf = 0, nFeat = 0, failed = null;

  for (const c of SELFTEST.inference_cases) {
    const x = c.x.map(v => (v === null ? NaN : v));
    const got = predict(BUNDLE, x);
    worstInf = Math.max(worstInf, Math.abs(got.raw - c.raw),
      Math.abs(got.calibrated - c.calibrated));
    nInf++;
    if (Math.abs(got.raw - c.raw) > tol && !failed) failed = 'inference';
  }
  for (const c of SELFTEST.feature_cases) {
    const f = seqFeatures(c.seq);
    for (const [k, v] of Object.entries(c.f)) {
      const d = Math.abs((f[k] ?? NaN) - v);
      if (Number.isFinite(d)) worstFeat = Math.max(worstFeat, d);
      if (!(Math.abs(d) <= 1e-6) && !failed) failed = 'features:' + k;
    }
    nFeat++;
  }

  if (failed) {
    el.className = 'badge fail';
    el.innerHTML = `<span class="dot"></span>INTEGRITY FAIL &mdash; ${failed}`;
  } else {
    el.className = 'badge pass';
    el.innerHTML = '<span class="dot"></span>PASS &middot; ' +
      `${nInf} predictions and ${nFeat} sequences reproduce the fitted model ` +
      `(max drift ${Math.max(worstInf, worstFeat).toExponential(1)})`;
  }
  el.title = 'This page recomputes reference cases exported from the Python pipeline. '
    + 'PASS means the arithmetic here matches the cross-validated model exactly.';
}

/* ------------------------------------------------------------ provenance */

function renderProvenance() {
  const p = BUNDLE.provenance;
  $('prov').innerHTML = [
    `dataset ${p.dataset_repo}@${p.dataset_commit}`,
    ...(p.data_fingerprint ? [`data sha256:${p.data_fingerprint}`] : []),
    `${p.n_rows} graded rows`,
    `${p.n_oligos} oligonucleotides`,
    `${p.n_groups} distinct sequences`,
    `model ${BUNDLE.model_name}`,
  ].map(t => `<span>${t}</span>`).join('');
}

function renderTiles() {
  const p = BUNDLE.provenance;
  const t = REPORT?.[`${BUNDLE.endpoint}_${BUNDLE.target}`]?.transparency;
  const at = t?.at_youden || {};
  const key = `${BUNDLE.endpoint}_${BUNDLE.target}`;
  const ml = REPORT?.[key]?.molecule_level || [];
  const mlBest = ml.filter(r => !/Baseline/.test(r.model))
    .sort((a, b) => b.auc - a.auc)[0];
  const mlDummy = ml.find(r => /Baseline/.test(r.model));

  const tiles = [
    ['Held-out ROC-AUC', fmt(p.oof_roc_auc), 'molecule-grouped, nested CV'],
    ['Sequence-only AUC', mlBest ? fmt(mlBest.auc) : '--',
      mlDummy ? `vs ${fmt(mlDummy.auc)} for chance` : 'one row per molecule'],
    ['Sensitivity', pct(at.sensitivity), `at threshold ${fmt(BUNDLE.threshold, 2)}`],
    ['Specificity', pct(at.specificity), 'same operating point'],
    ['Molecules', String(p.n_oligos), `${p.n_groups} distinct sequences`],
  ];
  $('tiles').innerHTML = tiles.map(([k, v, s]) =>
    `<div class="tile"><div class="k">${k}</div><div class="v">${v}</div>
     <div class="s">${s}</div></div>`).join('');

  const auc = p.oof_roc_auc;
  const judgement = auc >= 0.8 ? 'strong' : auc >= 0.7 ? 'moderate' : 'weak';
  const mlLine = mlBest ? `
    <p>The second tile is the stricter test. Collapse the corpus to one row per molecule,
    drop every exposure column, and ask whether sequence and chemistry alone separate the
    molecules that ever showed a signal from those that never did:
    <strong>${fmt(mlBest.auc)}</strong>
    (95% CI ${fmt(mlBest.auc_ci_lo, 2)}&ndash;${fmt(mlBest.auc_ci_hi, 2)},
    ${mlBest.n_molecules} molecules), against <strong>${fmt(mlDummy?.auc)}</strong> for a
    stratified dummy put through the identical procedure. So the molecule itself carries
    the signal; it is not an artefact of which studies happen to be in the corpus.</p>` : '';
  $('headline-note').innerHTML = `
    <h3>Read this before the number</h3>
    <p>An ROC-AUC of <strong>${fmt(auc)}</strong> is <strong>${judgement}</strong>
    discrimination. Given one molecule-and-exposure that produced a platelet signal and one
    that did not, the model ranks them correctly about <strong>${pct(auc)}</strong> of the
    time. That is useful for ordering a screening queue. It is not accurate enough to clear
    a candidate or to replace a platelet study.</p>
    ${mlLine}`;
}

/* ------------------------------------- what the exercise says about the data */

function renderDatasetClaim() {
  const p = BUNDLE.provenance;
  const key = `${BUNDLE.endpoint}_${BUNDLE.target}`;
  const ml = (REPORT[key]?.molecule_level || []).slice().sort((a, b) => b.auc - a.auc);
  const mlBest = ml.find(r => !/Baseline/.test(r.model));
  const mlDummy = ml.find(r => /Baseline/.test(r.model));
  const hyd = REPORT.hydrocephalus_grade_ge1?.audit;
  const hydMl = (REPORT.hydrocephalus_grade_ge1?.molecule_level || [])
    .slice().sort((a, b) => b.auc - a.auc)[0];
  const lk = REPORT.leakage_exhibit;
  const lc = REPORT[key]?.learningcurve || [];
  const lcFirst = lc[0], lcLast = lc[lc.length - 1];
  const contrast = (REPORT[key]?.contrast || [])[0];

  const items = [
    [`A model built on it works, and the margin is not luck.`,
      `${p.n_rows} graded measurements of ${p.n_oligos} molecules support a classifier at
       ROC-AUC <strong>${fmt(p.oof_roc_auc)}</strong> under nested, sequence-grouped
       cross-validation. Shuffling the outcome between molecules and re-running the whole
       procedure gives <strong>${fmt(contrast?.null_mean)}</strong>
       ${contrast?.p_vs_null != null && contrast.p_vs_null < 0.0001
         ? '(p &lt; 0.0001)' : ''}. The curation is carrying real information.`],

    [`The signal sits in the molecules, not in the bookkeeping.`,
      `Collapse the corpus to one row per molecule, drop every exposure column, and sequence
       and chemistry alone still separate the molecules that ever showed a platelet signal
       from those that never did: <strong>${fmt(mlBest?.auc)}</strong>
       (95% CI ${fmt(mlBest?.auc_ci_lo, 2)}&ndash;${fmt(mlBest?.auc_ci_hi, 2)},
       ${mlBest?.n_molecules} independent molecules) against
       <strong>${fmt(mlDummy?.auc)}</strong> for chance. The dataset captured properties of
       the compounds, not artefacts of which studies happen to be in it.`],

    [`Its structure makes leakage findable.`,
      `Because the schema records the measured readout separately from the curated grade, a
       column that silently restates the outcome could be identified and excluded. Left in,
       <span class="mono xs">effect_direction</span> lifts the same model to
       <strong>${fmt(lk?.leaky_auc)}</strong>. A dataset that lets a modeller catch that is
       worth more than one that quietly rewards it.`],

    [`Its limits are legible rather than hidden.`,
      `The identical pipeline run on hydrocephalus returns an honest negative:
       ${hyd?.oligos_with_usable_sequence} of ${hyd?.oligos_total} molecules carry a usable
       sequence and ${hyd?.groups_with_positive_ge1} ever show an event, giving a
       molecule-level CI of
       ${hydMl ? `${fmt(hydMl.auc_ci_lo, 2)}&ndash;${fmt(hydMl.auc_ci_hi, 2)}` : 'n/a'}
       &mdash; too wide to support any claim. No predictor is offered for it. The same
       applies to severity, which fails its permutation test. Both are reported here in
       full.`],

    [`It has not been exhausted.`,
      `Performance was still climbing when the molecules ran out:
       ${lcFirst ? fmt(lcFirst.roc_auc) : ''} at ${lcFirst ? Math.round(100 * lcFirst.train_group_fraction) : ''}%
       of the training molecules, ${lcLast ? fmt(lcLast.roc_auc) : ''} at 100%. Further
       curation of the same kind should keep moving it, which is an argument about the
       method, not only about this release.`],
  ];

  $('claimbox').innerHTML = `
    <p class="small muted" style="max-width:70ch;margin:0 0 14px">The predictor is a
    demonstration, not the point. The question underneath it is whether this corpus is
    usable for machine learning at all. Five findings from the work on this page bear on
    that, each reproducible from the code and data in the repository.</p>
    ${items.map(([h, b], i) => `<div class="note" style="margin:10px 0">
      <h3 style="font-size:.97rem"><span class="mono xs muted">${String(i + 1).padStart(2, '0')}</span>
        &nbsp; ${h}</h3><p>${b}</p></div>`).join('')}`;
}

/* ----------------------------------------------- plain-language trust panel */

function renderPlain() {
  const p = BUNDLE.provenance;
  const t = REPORT?.[`${BUNDLE.endpoint}_${BUNDLE.target}`]?.transparency;
  const at = t?.at_youden || {};
  const auc = p.oof_roc_auc;
  const inTen = (10 * auc).toFixed(0);
  const sens = Math.round(100 * (at.sensitivity ?? 0));
  const spec = Math.round(100 * (at.specificity ?? 0));

  $('plain-good').innerHTML = `
    <h3>What it is good for</h3>
    <ul class="tight plain">
      <li><strong>Putting candidates in order.</strong> Given one molecule that went on to
      show a platelet drop and one that did not, the tool puts the riskier one first about
      <strong>${inTen} times out of 10</strong>. That is enough to decide which of a dozen
      designs you test first.</li>
      <li><strong>Telling you what was actually seen.</strong> Every score comes with the
      share of real measurements at that score that showed a platelet drop, and how many
      measurements that share is based on. If the number is thin, you can see that it is
      thin.</li>
      <li><strong>Flagging unfamiliar molecules.</strong> If a sequence looks nothing like
      anything in the corpus, the tool says so instead of returning a confident number.</li>
      <li><strong>Reading the chemistry, not just the bases.</strong> Backbone, sugar
      modifications, gapmer layout, conjugate, dose, species and duration all feed the
      score, and the panel beside your result shows which of them moved it.</li>
    </ul>`;

  $('plain-bad').innerHTML = `
    <h3>What it cannot do</h3>
    <ul class="tight plain">
      <li><strong>It cannot clear a molecule.</strong> At the setting shown it catches about
      <strong>${sens} in 100</strong> of the molecules that really do cause a platelet drop,
      and correctly clears about <strong>${spec} in 100</strong> that do not. A low score
      means keep it in the queue, never skip the platelet study.</li>
      <li><strong>It cannot tell you how bad it would be.</strong> Predicting severity rather
      than occurrence failed outright on this corpus &mdash; no better than shuffled
      labels.</li>
      <li><strong>It does not know your target.</strong> There is nothing in the model about
      which gene is silenced or where the molecule binds off-target. Two molecules with the
      same chemistry and different targets get the same score.</li>
      <li><strong>It is built on ${p.n_oligos} molecules.</strong> That is a small corpus for
      a chemical space this large, and the tool is still learning from each new one &mdash;
      performance had not levelled off when we ran out of data.</li>
    </ul>`;
}

/* ------------------------------------------------------------------ form */

const SUGARS = [['sug_MOE', "2'-MOE"], ['sug_LNA', 'LNA'], ['sug_cEt', 'cEt'],
  ['sug_OMe', "2'-O-Me"], ['sug_2F', "2'-F"], ['sug_DNA', 'DNA'],
  ['sug_RNA', 'RNA'], ['sug_PMO', 'PMO'], ['sug_tcDNA', 'tcDNA']];

function levelsFor(prefix) {
  return BUNDLE.feature_names
    .filter(n => n.startsWith(prefix + '_'))
    .map(n => n.slice(prefix.length + 1))
    .filter(v => v !== 'OTHER');
}

function pretty(v) {
  return v === 'ABSENT' ? 'not stated'
    : v.toLowerCase().replace(/_/g, ' ');
}

function fillSelect(id, prefix, preferred) {
  const el = $(id);
  const levels = levelsFor(prefix);
  // Offer "other" only where training actually produced an <prefix>_OTHER
  // column. Without one, choosing it left the whole block at zero -- a state the
  // model never saw -- instead of routing to a real level.
  const hasOther = BUNDLE.feature_names.includes(prefix + '_OTHER');
  el.innerHTML = levels.map(v =>
    `<option value="${v}">${pretty(v)}</option>`).join('')
    + (hasOther ? '<option value="__OTHER__">other / not listed</option>' : '');
  if (preferred && levels.includes(preferred)) el.value = preferred;
}

const EXAMPLES = [
  { label: 'Mipomersen-like gapmer', seq: 'GCCTCAGTCTGCTTCGCACC', cls: 'ASO_GAPMER',
    bb: 'FULL_PS', gapmer: '5-10-5', ps: '19', sugars: ['sug_MOE', 'sug_DNA'],
    study: 'CLINICAL', species: 'HUMAN', route: 'SUBCUTANEOUS', dose: '200',
    doseunit: 'mg', dur: '26 weeks' },
  { label: 'High-CpG screening ASO', seq: 'TCCATGACGTTCCTGACGTT', cls: 'ASO_GAPMER',
    bb: 'FULL_PS', gapmer: '5-10-5', ps: '19', sugars: ['sug_MOE', 'sug_DNA'],
    study: 'ANIMAL_INVIVO', species: 'MOUSE', route: 'SUBCUTANEOUS', dose: '50',
    doseunit: 'mg/kg', dur: '13 weeks' },
  { label: 'G-rich aptamer', seq: 'GGGAGGACGATGCGGGGGGGG', cls: 'APTAMER',
    bb: 'FULL_PO', gapmer: '', ps: '0', sugars: ['sug_DNA'],
    study: 'CLINICAL', species: 'HUMAN', route: 'INTRAVENOUS', dose: '10',
    doseunit: 'mg/kg', dur: '28 days' },
];

function buildForm() {
  $('sugars').innerHTML = SUGARS.map(([k, lab]) =>
    `<label><input type="checkbox" id="${k}"> ${lab}</label>`).join('');

  fillSelect('cls', 'cls', 'ASO_GAPMER');
  fillSelect('bb', 'bb', 'FULL_PS');
  fillSelect('study', 'study', 'CLINICAL');
  fillSelect('species', 'sp', 'HUMAN');
  fillSelect('route', 'route');

  $('examples').innerHTML = EXAMPLES.map((e, i) =>
    `<button type="button" class="ghost" data-ex="${i}">${e.label}</button>`).join('');
  $('examples').addEventListener('click', ev => {
    const i = ev.target.dataset.ex;
    if (i == null) return;
    loadExample(EXAMPLES[+i]);
  });

  loadExample(EXAMPLES[0]);
}

function loadExample(e) {
  $('seq').value = e.seq;
  for (const [k] of SUGARS) $(k).checked = e.sugars.includes(k);
  for (const [id, v] of [['cls', e.cls], ['bb', e.bb], ['study', e.study],
    ['species', e.species], ['route', e.route]]) {
    const el = $(id);
    if (!el) continue;
    el.value = [...el.options].some(o => o.value === v) ? v : '__OTHER__';
  }
  $('gapmer').value = e.gapmer; $('ps').value = e.ps;
  $('dose').value = e.dose; $('doseunit').value = e.doseunit; $('dur').value = e.dur;
  $('conj').value = '';
  seqInfo();
  run();
}

function seqInfo() {
  const raw = $('seq').value;
  const s = cleanSeq(raw);
  const el = $('seqinfo');
  if (!raw.trim()) { el.textContent = '\u00a0'; return; }
  if (!s) {
    el.innerHTML = '<span style="color:var(--crit)">not a usable sequence &mdash; '
      + 'needs at least 8 bases from A, C, G, T or U</span>';
    return;
  }
  const f = seqFeatures(s);
  el.textContent = `${s.length} nt \u00b7 GC ${(100 * f.frac_GC).toFixed(0)}% `
    + `\u00b7 ${f.cpg_count} CpG \u00b7 longest G-run ${f.g_run_max}`;
}

/* ------------------------------------------------------------ prediction */

/* subject_class as the corpus defines it, from study type and species.
 * Falls back to a level that exists in this scope: the platelet-count subset has
 * no in-vitro or animal-ex-vivo rows, so naming one would silently zero the
 * whole block again. */
function subjectClass(study, species) {
  const human = species === 'HUMAN';
  const want =
    study === 'CLINICAL' ? ['HUMAN_CLINICAL']
      : study === 'ANIMAL_INVIVO' ? ['ANIMAL_IN_VIVO']
        : study === 'EX_VIVO' ? (human ? ['HUMAN_EX_VIVO'] : ['ANIMAL_EX_VIVO', 'HUMAN_EX_VIVO'])
          : study === 'IN_VITRO' ? (human ? ['HUMAN_IN_VITRO'] : ['ANIMAL_IN_VITRO'])
            : species === 'MULTI_SPECIES' ? ['MULTI_SPECIES'] : [];
  for (const w of want) {
    if (BUNDLE.feature_names.includes('subj_' + w)) return w;
  }
  return 'UNSPECIFIED';
}

function buildVector() {
  const names = BUNDLE.feature_names;
  const x = new Array(names.length).fill(NaN);
  const idx = Object.fromEntries(names.map((n, i) => [n, i]));
  const set = (k, v) => { if (k in idx) x[idx[k]] = v; };

  const seq = cleanSeq($('seq').value);
  if (!seq) return { error: 'Enter a sequence of at least 8 bases (A, C, G, T or U).' };

  for (const [k, v] of Object.entries(seqFeatures(seq))) set(k, v);

  const sugarText = SUGARS.filter(([k]) => $(k).checked)
    .map(([, lab]) => lab).join(' ');
  const chem = chemFeatures({
    sugar_modifications: sugarText,
    gapmer_design: $('gapmer').value,
    ps_count: $('ps').value,
    conjugate: $('conj').value,
    length_nt: String(seq.length),
  });
  for (const [k, v] of Object.entries(chem)) set(k, v);
  // the checkbox state is authoritative, not the regex over free text
  for (const [k] of SUGARS) set(k, $(k).checked ? 1 : 0);
  set('sug_n_distinct', SUGARS.filter(([k]) => $(k).checked).length);

  const [dlog, dcls] = parseDose($('dose').value, $('doseunit').value);
  set('dose_log10', dlog);
  const dd = parseDurationDays($('dur').value);
  set('duration_days', dd);
  set('duration_log', Number.isFinite(dd) && dd > 0 ? Math.log10(dd) : NaN);

  const pick = id => {
    const v = $(id)?.value;
    return v === '__OTHER__' ? '\u0000unseen' : v;
  };
  const study = pick('study');
  const species = pick('species');

  setCategorical(x, names, 'cls', pick('cls'));
  setCategorical(x, names, 'bb', pick('bb'));
  setCategorical(x, names, 'study', study);
  setCategorical(x, names, 'sp', species);
  setCategorical(x, names, 'route', pick('route'));
  setCategorical(x, names, 'doseu', dcls.toUpperCase());

  // subject_class is not a free choice: in the corpus it is determined by the
  // study type and the species. An earlier version passed the study value
  // straight into this block, so none of its levels ever matched and all five
  // columns stayed at zero -- a combination that appears nowhere in training.
  setCategorical(x, names, 'subj', subjectClass(study, species));

  // every one-hot block that was not set should read 0, not missing
  for (const pfx of ['cls', 'bb', 'study', 'subj', 'sp', 'route', 'doseu']) {
    for (const n of names) {
      if (n.startsWith(pfx + '_') && !Number.isFinite(x[idx[n]])) x[idx[n]] = 0;
    }
  }
  return { x, seq };
}

function run() {
  const built = buildVector();
  const box = $('result');
  if (built.error) {
    box.innerHTML = `<p class="small" style="color:var(--crit);margin:0">${built.error}</p>`;
    $('contrib').innerHTML = '';
    return;
  }
  const { x, seq } = built;
  const out = predict(BUNDLE, x);
  const p = out.calibrated;   // identical to raw: no calibration map is shipped
  const thr = BUNDLE.threshold;
  const band_ = (BUNDLE.score_bands || []).find(
    (b, i, a) => p >= b.lo && (p < b.hi || i === a.length - 1));
  const dom = domainCheck(BUNDLE, x, seq);
  const t = REPORT?.[`${BUNDLE.endpoint}_${BUNDLE.target}`]?.transparency;
  const at = t?.at_youden || {};

  const band = p >= Math.max(thr, 0.6) ? ['high', 'elevated risk']
    : p >= thr ? ['mid', 'above threshold']
      : p >= thr * 0.6 ? ['mid', 'borderline'] : ['low', 'below threshold'];

  const col = band[0] === 'high' ? 'var(--crit)' : band[0] === 'mid' ? 'var(--warn)' : 'var(--ok)';

  box.innerHTML = `
    <div class="verdict">
      <div class="gauge">${gauge(p, thr, col)}</div>
      <div class="vmain">
        <div class="prob" style="color:${col}">${(100 * p).toFixed(0)}<span
          style="font-size:1rem;color:var(--muted)"> / 100</span></div>
        <div class="xs muted">platelet-risk score</div>
        <div class="band ${band[0]}">${band[1]}</div>
        <dl class="readout" style="margin-top:13px">
          ${band_ ? `<dt>In real data</dt><dd>Molecules scoring
            <strong>${Math.round(100 * band_.lo)}&ndash;${Math.round(100 * band_.hi)}</strong>
            showed a platelet drop in <strong>${pct(band_.observed)}</strong> of
            ${band_.n} measurements the model had never seen
            <span class="muted">(${pct(band_.ci_lo)}&ndash;${pct(band_.ci_hi)} allowing for
            chance)</span>.</dd>` : ''}
          <dt>Above&nbsp;/&nbsp;below</dt><dd>The alert line sits at
            ${Math.round(100 * thr)}. ${p >= thr
              ? 'This molecule is above it.' : 'This molecule is below it.'}</dd>
        </dl>
      </div>
    </div>
    <div class="stripe" style="background:linear-gradient(90deg,var(--ok),var(--warn),var(--crit))"></div>
    ${domainHTML(dom)}`;

  renderContributions(x, seq);
}

function gauge(p, thr, col) {
  const R = 38, C = 2 * Math.PI * R, on = C * Math.min(Math.max(p, 0), 1);
  const tx = 50 + (R + 6) * Math.cos(2 * Math.PI * thr - Math.PI / 2);
  const ty = 50 + (R + 6) * Math.sin(2 * Math.PI * thr - Math.PI / 2);
  const tx2 = 50 + (R - 7) * Math.cos(2 * Math.PI * thr - Math.PI / 2);
  const ty2 = 50 + (R - 7) * Math.sin(2 * Math.PI * thr - Math.PI / 2);
  return `<svg width="100" height="100" viewBox="0 0 100 100" role="img"
      aria-label="risk ${(100 * p).toFixed(0)} percent">
    <circle cx="50" cy="50" r="${R}" fill="none" stroke="var(--line)" stroke-width="9"/>
    <circle cx="50" cy="50" r="${R}" fill="none" stroke="${col}" stroke-width="9"
      stroke-dasharray="${on} ${C - on}" stroke-linecap="butt"
      transform="rotate(-90 50 50)"/>
    <line x1="${tx}" y1="${ty}" x2="${tx2}" y2="${ty2}" stroke="var(--ink)" stroke-width="1.5"/>
  </svg>`;
}

function domainHTML(d) {
  const near = d.nearest;
  const nearLine = near?.sequence
    ? `<dt>Closest&nbsp;match</dt><dd><span class="mono xs">${near.sequence}</span>
       <span class="muted xs">&nbsp;&mdash; shares ${pct(near.similarity)} of its short
       base runs with yours</span></dd>` : '';
  if (d.inDomain) {
    return `<h3 style="font-size:.95rem">This molecule is familiar</h3>
      <p class="small muted" style="margin:.2rem 0">It resembles molecules the tool has data
      on, so the score is the tool being used as intended.</p>
      <dl class="readout">${nearLine}</dl>`;
  }
  return `<div class="note warn" style="margin:12px 0 0">
    <h3 style="font-size:.95rem">Unlike anything in the data &mdash; treat this score as unreliable</h3>
    <ul class="tight">${d.reasons.map(r => `<li>${r}</li>`).join('')}</ul>
    <dl class="readout">${nearLine}</dl>
  </div>`;
}

/* Local attribution by marginalisation.
 *
 * For each block we replace that block's values with the values from a real
 * training molecule, score, and average over ~150 of them. The contribution is
 * how much the entered values raise or lower the probability against what a
 * typical molecule in the corpus would have given. Substituting real rows rather
 * than a column-wise median matters: the median row is not a molecule, and the
 * attribution it yields describes that synthetic point rather than this one. */
function renderContributions(x, seq) {
  const names = BUNDLE.feature_names, blocks = BUNDLE.feature_blocks;
  const bg = BUNDLE.background || [];
  const base = predict(BUNDLE, x).calibrated;
  const rows = [];
  for (const blk of ['SEQ', 'CHEM', 'CTX']) {
    const cols = [];
    for (let i = 0; i < names.length; i++) if (blocks[i] === blk) cols.push(i);
    if (!bg.length || !cols.length) { rows.push([blk, 0, 0]); continue; }
    let sum = 0, sumsq = 0;
    for (const row of bg) {
      const y = x.slice();
      for (const i of cols) y[i] = row[i] === null ? NaN : row[i];
      const p = predict(BUNDLE, y).calibrated;
      sum += p; sumsq += p * p;
    }
    const mean = sum / bg.length;
    const sd = Math.sqrt(Math.max(0, sumsq / bg.length - mean * mean));
    rows.push([blk, base - mean, sd]);
  }
  const labels = { SEQ: 'The sequence itself', CHEM: 'Backbone and modifications',
    CTX: 'Dose, species, duration' };
  const max = Math.max(0.02, ...rows.map(r => Math.abs(r[1])));
  $('contrib').innerHTML = `<div class="card" style="margin-top:14px">
    <h3 style="font-size:.95rem">What moved this score</h3>
    <p class="xs muted" style="margin:.1rem 0 .7rem">Each row swaps that part of your entry
    for the same part taken from ${bg.length} real molecules in the data, one at a time, and
    shows how far the score shifts on average. Red means your entry pushes the risk up,
    green means it pulls the risk down.</p>
    ${rows.map(([b, d, sd]) => {
      const w = 100 * Math.abs(d) / max / 2;
      const left = d >= 0 ? 50 : 50 - w;
      const c = d >= 0 ? 'var(--crit)' : 'var(--ok)';
      return `<div style="display:grid;grid-template-columns:132px 1fr 52px;
        gap:9px;align-items:center;margin:5px 0" title="spread across substitutions: ${(100 * sd).toFixed(0)}pp">
        <span class="xs">${labels[b]}</span>
        <span style="position:relative;height:13px;background:var(--surface-2);border-radius:2px">
          <span style="position:absolute;left:50%;top:0;bottom:0;width:1px;background:var(--line)"></span>
          <span style="position:absolute;left:${left}%;width:${w}%;top:2px;bottom:2px;
            background:${c};border-radius:1px"></span>
        </span>
        <span class="mono xs" style="text-align:right">${d >= 0 ? '+' : ''}${(100 * d).toFixed(0)}pp</span>
      </div>`;
    }).join('')}
  </div>`;
}

/* ------------------------------------------------------------- the tables */

const CMP_COLS = [
  ['model', 'Model', null], ['roc_auc', 'ROC-AUC', 3], ['roc_auc_sd', '±SD', 3],
  ['roc_auc_lo', '95% lo', 3], ['roc_auc_hi', '95% hi', 3],
  ['pr_auc', 'PR-AUC', 3], ['balanced_acc', 'Bal. acc.', 3],
  ['mcc', 'MCC', 3], ['brier', 'Brier', 3],
];

function renderComparison() {
  const keys = Object.keys(REPORT).filter(k => REPORT[k]?.table);
  $('cmptables').innerHTML = keys.map(k => {
    const d = REPORT[k], a = d.audit || {};
    const best = d.table[0]?.model;
    return `<div style="margin:22px 0 0">
      <h3>${titleFor(k)}</h3>
      <p class="xs muted mono" style="margin:.1rem 0 .6rem">
        ${a.rows_in_scope ?? '?'} rows &middot; ${a.n_oligos ?? '?'} oligos &middot;
        ${a.n_groups ?? '?'} distinct sequences &middot;
        ${a.class_balance_grade_ge1 ? `${a.class_balance_grade_ge1.pos} positive / ${a.class_balance_grade_ge1.neg} negative` : ''}
      </p>
      <div class="tscroll"><table>
        <thead><tr>${CMP_COLS.map(c => `<th>${c[1]}</th>`).join('')}</tr></thead>
        <tbody>${d.table.map(r => {
          const cls = r.model === best ? 'best' : /Baseline/.test(r.model) ? 'baseline' : '';
          return `<tr class="${cls}">${CMP_COLS.map(c =>
            `<td>${c[2] == null ? r[c[0]] : fmt(r[c[0]], c[2])}</td>`).join('')}</tr>`;
        }).join('')}</tbody>
      </table></div></div>`;
  }).join('');
}

function titleFor(k) {
  if (k.startsWith('thrombocytopenia_grade_ge1')) return 'Thrombocytopenia, any grade (CTCAE ≥1)';
  if (k.startsWith('thrombocytopenia_grade_ge2')) return 'Thrombocytopenia, moderate to severe (≥2)';
  if (k.startsWith('hydrocephalus')) return 'Hydrocephalus, any grade';
  return k;
}

/* ------------------------------------------------------ validation blocks */

function renderValidation() {
  const key = `${BUNDLE.endpoint}_${BUNDLE.target}`;
  const d = REPORT[key] || {};
  const parts = [];

  parts.push(`<div class="note">
    <h3>The split is grouped by sequence</h3>
    <p>The corpus holds several measurements of the same molecule. Splitting rows at random
    lets a model memorise a molecule in training and be rewarded for recognising it in test.
    Every figure here instead groups rows by exact sequence, so a molecule is wholly in
    training or wholly held out. Hyperparameters are chosen by a grouped search
    <em>inside</em> each training fold, never on the fold being scored.</p></div>`);

  if (d.contrast?.length) {
    parts.push(`<h3 style="margin-top:22px">What the protocol is worth</h3>
      <div class="tscroll"><table>
        <thead><tr><th>Model</th><th>Grouped (reported)</th><th>Ungrouped (inflated)</th>
        <th>Label-shuffled null</th><th>Null mean 95th pct</th><th>p vs null</th></tr></thead>
        <tbody>${d.contrast.map(r => `<tr>
          <td>${r.model}</td><td>${fmt(r.grouped)}</td>
          <td>${fmt(r.ungrouped_rowlevel)}</td>
          <td>${fmt(r.null_mean)}</td>
          <td>${fmt(r.null_mean_p95)}</td>
          <td>${r.p_vs_null == null || !Number.isFinite(+r.p_vs_null) ? '--'
            : (r.p_vs_null < 0.0001 ? '&lt;0.0001' : fmt(r.p_vs_null, 3))}</td>
        </tr>`).join('')}</tbody></table></div>
      <p class="xs muted" style="margin-top:7px">The ungrouped column is what the same code
      reports when molecules are allowed on both sides of the split &mdash; about a tenth of
      an AUC point, handed over for free by a choice of splitter. The null column shuffles the
      outcome between molecules and re-runs the whole procedure; the p-value compares the
      observed mean against the bootstrapped distribution of the null <em>mean</em>, not
      against single null folds, which swing far too widely to test anything.</p>`);
  }

  if (REPORT.leakage_exhibit) {
    const e = REPORT.leakage_exhibit;
    parts.push(`<div class="note crit">
      <h3>Leakage exhibit: the number we did not report</h3>
      <p>The severity grade is derived from the measured platelet readout. One curated
      column, <span class="mono">effect_direction</span>, records whether that count fell.
      Leaving it in the feature set lifts the same Random Forest from
      <strong>${fmt(e.honest_auc)}</strong> to <strong>${fmt(e.leaky_auc)}</strong>
      under identical grouped validation.</p>
      <p>${e.note} It is excluded, along with the raw readout, the effect size and the event
      counts. A published AUC near ${fmt(e.leaky_auc, 2)} on this corpus should be read as a
      leakage report, not a model.</p></div>`);
  }

  if (d.molecule_level?.length) {
    const ml = d.molecule_level.slice().sort((a, b) => b.auc - a.auc);
    const m0 = ml[0];
    parts.push(`<h3 style="margin-top:22px">Sequence and chemistry on their own</h3>
      <p class="small muted" style="margin:.1rem 0 .5rem">The table in section 02 scores rows,
      where the model is also told the dose, species and duration. This one collapses the
      corpus to one row per molecule, drops every exposure column, and relabels as
      &ldquo;this molecule showed a signal at least once&rdquo;. Each row is then an
      independent molecule, so nothing is averaged and the dummy returns to chance &mdash;
      which is the check that the metric is sound. ${m0.n_molecules} molecules,
      ${m0.n_positive} positive, grouped so molecules sharing a sequence stay together.</p>
      <div class="tscroll"><table><thead><tr><th>Model</th><th>ROC-AUC</th>
        <th>95% CI</th><th>Rep. SD</th><th>PR-AUC</th><th>Over chance</th></tr></thead>
        <tbody>${ml.map(r => {
          const cls = /Baseline/.test(r.model) ? 'baseline' : (r === m0 ? 'best' : '');
          return `<tr class="${cls}"><td>${r.model}</td><td>${fmt(r.auc)}</td>
            <td>${fmt(r.auc_ci_lo, 2)}&ndash;${fmt(r.auc_ci_hi, 2)}</td>
            <td>${fmt(r.auc_rep_sd, 3)}</td><td>${fmt(r.pr_auc)}</td>
            <td>${r.auc_over_dummy == null ? '--' : (r.auc_over_dummy >= 0 ? '+' : '') + fmt(r.auc_over_dummy, 3)}</td></tr>`;
        }).join('')}</tbody></table></div>`);
  }

  if (d.ablation?.length) {
    parts.push(`<h3 style="margin-top:22px">Where the signal lives</h3>
      <p class="small muted" style="margin:.1rem 0 .5rem">The same model, re-tuned and
      re-scored on each block of inputs alone.</p>
      ${barChart(d.ablation.map(r => [r.feature_set, r.roc_auc, r.n_features]), 0.5)}`);
  }

  if (d.learningcurve?.length) {
    parts.push(`<h3 style="margin-top:22px">Would more molecules help?</h3>
      <p class="small muted" style="margin:.1rem 0 .5rem">Held-out folds stay fixed while the
      number of training molecules is cut back.</p>
      ${lineChart(d.learningcurve.map(r => [r.approx_train_groups, r.roc_auc, r.roc_auc_sd]),
        'training molecules', 'ROC-AUC')}`);
  }

  if (d.calibration?.length) {
    parts.push(`<h3 style="margin-top:22px">What the score means</h3>
      <p class="small muted" style="margin:.1rem 0 .5rem">Out-of-fold predictions in deciles,
      score against observed rate. The model runs below the diagonal at the top end: rows it
      scores around 0.60 come back near 0.89 observed. The score ranks well and understates
      absolute risk, which is why it is labelled a score rather than a probability.</p>
      ${calChart(d.calibration)}`);
  }

  if (REPORT.calibrator_comparison?.length) {
    const cc = REPORT.calibrator_comparison;
    parts.push(`<div class="note warn">
      <h3>Why no calibration curve is applied</h3>
      <p>The obvious fix for that understatement is to fit a calibration map. The first
      version of this page did exactly that, with isotonic regression, and it was a mistake:
      the map collapsed the output into 18 distinct values, so unrelated molecules returned
      identical numbers. Compared per fold under the protocol actually deployed, no
      calibrator beats leaving the score alone.</p>
      <div class="tscroll" style="margin-top:9px"><table>
        <thead><tr><th>Calibrator</th><th>ROC-AUC</th><th>Brier</th><th>Log loss</th>
          <th>ECE</th><th>Distinct outputs</th></tr></thead>
        <tbody>${cc.map(r => `<tr class="${/none/.test(r.calibrator) ? 'best' : ''}">
          <td>${r.calibrator}</td><td>${fmt(r.roc_auc)}</td><td>${fmt(r.brier)}</td>
          <td>${fmt(r.log_loss)}</td><td>${fmt(r.ece)}</td>
          <td>${r.distinct_outputs}</td></tr>`).join('')}</tbody></table></div>
      <p class="xs muted" style="margin-top:7px">Platt preserves ROC-AUC exactly, as any
      monotone map must, which is the check that this comparison is set up correctly. A
      single isotonic fit loses 0.09 of it outright by turning distinct scores into ties.
      With 123 independent sequences a fitted map does not survive the move to a new fold,
      so the page ships the raw score and the observed rate per band instead.</p>
      </div>`);
  }

  if (BUNDLE.score_bands?.length) {
    parts.push(`<h3 style="margin-top:22px">Observed rate by score band</h3>
      <p class="small muted" style="margin:.1rem 0 .5rem">What the score is worth, measured
      rather than modelled: every held-out prediction binned by score, with the share that
      turned out positive and a 95% Wilson interval. This is the lookup behind the
      &ldquo;observed in this band&rdquo; line in the result panel.</p>
      <div class="tscroll"><table><thead><tr><th>Score band</th><th>Observed</th>
        <th>95% CI</th><th>Positives</th><th>n</th></tr></thead><tbody>
        ${BUNDLE.score_bands.map(b => `<tr>
          <td class="mono">${b.lo.toFixed(2)}&ndash;${b.hi.toFixed(2)}</td>
          <td>${pct(b.observed)}</td>
          <td>${pct(b.ci_lo)}&ndash;${pct(b.ci_hi)}</td>
          <td>${b.positives}</td><td>${b.n}</td></tr>`).join('')}
      </tbody></table></div>`);
  }

  if (d.importance?.length) {
    const top = d.importance.slice(0, 14);
    parts.push(`<h3 style="margin-top:22px">Which inputs the model uses</h3>
      <p class="small muted" style="margin:.1rem 0 .5rem">Permutation importance measured on
      held-out folds only, as loss of ROC-AUC when one input is scrambled. The direction
      column is the rank correlation of that input with the observed outcome.</p>
      <div class="tscroll"><table><thead><tr><th>Input</th><th>Block</th>
        <th>AUC lost</th><th>±SD</th><th>Direction</th></tr></thead><tbody>
        ${top.map(r => `<tr><td class="mono" style="font-size:.78rem">${r.feature}</td>
          <td>${r.block ?? ''}</td><td>${fmt(r.auc_drop_mean, 4)}</td>
          <td>${fmt(r.auc_drop_sd, 4)}</td>
          <td>${r.corr_with_outcome == null || !Number.isFinite(+r.corr_with_outcome) ? '--'
            : (+r.corr_with_outcome >= 0 ? '↑ ' : '↓ ') + fmt(Math.abs(r.corr_with_outcome), 2)}</td>
        </tr>`).join('')}</tbody></table></div>`);
  }

  $('valblocks').innerHTML = parts.join('');
}

function barChart(rows, lo) {
  const W = 620, rowH = 26, H = rows.length * rowH + 26, labelW = 196;
  const hi = Math.max(...rows.map(r => r[1]), 0.8);
  const sx = v => labelW + (v - lo) / (hi - lo) * (W - labelW - 54);
  let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto" role="img">`;
  for (let i = 0; i <= 4; i++) {
    const v = lo + (hi - lo) * i / 4;
    s += `<line class="gridl" x1="${sx(v)}" y1="14" x2="${sx(v)}" y2="${H - 14}"/>
      <text x="${sx(v)}" y="${H - 3}" text-anchor="middle">${v.toFixed(2)}</text>`;
  }
  rows.forEach((r, i) => {
    const y = 16 + i * rowH;
    const dim = /only/.test(r[0]) ? ' dim' : '';
    s += `<text class="lbl" x="0" y="${y + 13}" style="font-family:var(--body);font-size:11px">${r[0]}</text>
      <rect class="bar${dim}" x="${labelW}" y="${y + 4}" width="${Math.max(1, sx(r[1]) - labelW)}" height="14" rx="1"/>
      <text x="${sx(r[1]) + 5}" y="${y + 15}" class="lbl">${r[1].toFixed(3)}</text>`;
  });
  return s + '</svg>';
}

function lineChart(rows, xlab, ylab) {
  const W = 620, H = 210, L = 46, R = 14, T = 14, B = 34;
  const xs = rows.map(r => r[0]), ys = rows.map(r => r[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs);
  const y0 = Math.min(...ys) - 0.04, y1 = Math.max(...ys) + 0.04;
  const sx = v => L + (v - x0) / Math.max(x1 - x0, 1e-9) * (W - L - R);
  const sy = v => H - B - (v - y0) / Math.max(y1 - y0, 1e-9) * (H - T - B);
  let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto" role="img">`;
  for (let i = 0; i <= 4; i++) {
    const v = y0 + (y1 - y0) * i / 4;
    s += `<line class="gridl" x1="${L}" y1="${sy(v)}" x2="${W - R}" y2="${sy(v)}"/>
      <text x="${L - 6}" y="${sy(v) + 3}" text-anchor="end">${v.toFixed(2)}</text>`;
  }
  const band = rows.map(r => `${sx(r[0])},${sy(r[1] + (r[2] || 0))}`).join(' ')
    + ' ' + rows.slice().reverse().map(r => `${sx(r[0])},${sy(r[1] - (r[2] || 0))}`).join(' ');
  s += `<polygon points="${band}" fill="var(--accent)" opacity=".13"/>`;
  s += `<polyline points="${rows.map(r => `${sx(r[0])},${sy(r[1])}`).join(' ')}"
    fill="none" stroke="var(--accent)" stroke-width="2"/>`;
  rows.forEach(r => {
    s += `<circle cx="${sx(r[0])}" cy="${sy(r[1])}" r="3.2" fill="var(--accent)"/>
      <text x="${sx(r[0])}" y="${H - B + 13}" text-anchor="middle">${r[0]}</text>`;
  });
  s += `<line class="ax" x1="${L}" y1="${H - B}" x2="${W - R}" y2="${H - B}"/>
    <text x="${(W) / 2}" y="${H - 3}" text-anchor="middle">${xlab}</text>
    <text x="4" y="${T + 4}">${ylab}</text></svg>`;
  return s;
}

function calChart(rows) {
  const S = 230, P = 34;
  const sx = v => P + v * (S - P - 10), sy = v => S - P - v * (S - P - 10);
  let s = `<svg viewBox="0 0 ${S} ${S}" style="width:min(100%,300px);height:auto" role="img">`;
  s += `<line x1="${sx(0)}" y1="${sy(0)}" x2="${sx(1)}" y2="${sy(1)}"
    stroke="var(--muted)" stroke-dasharray="3 3" stroke-width="1"/>`;
  for (const v of [0, 0.5, 1]) {
    s += `<text x="${sx(v)}" y="${S - 8}" text-anchor="middle">${v}</text>
      <text x="${P - 7}" y="${sy(v) + 3}" text-anchor="end">${v}</text>`;
  }
  s += `<polyline points="${rows.map(r => `${sx(r.predicted)},${sy(r.observed)}`).join(' ')}"
    fill="none" stroke="var(--accent)" stroke-width="2"/>`;
  rows.forEach(r => {
    s += `<circle cx="${sx(r.predicted)}" cy="${sy(r.observed)}" r="3.4" fill="var(--accent)">
      <title>n=${r.n}: predicted ${r.predicted.toFixed(2)}, observed ${r.observed.toFixed(2)}</title></circle>`;
  });
  s += `<line class="ax" x1="${P}" y1="${S - P}" x2="${S - 10}" y2="${S - P}"/>
    <line class="ax" x1="${P}" y1="${S - P}" x2="${P}" y2="10"/>
    <text x="${S / 2}" y="${S + 0}" text-anchor="middle"></text></svg>
    <div class="xs muted">horizontal: predicted probability &nbsp;&middot;&nbsp; vertical: observed rate</div>`;
  return s;
}

function renderLimits() {
  const p = BUNDLE.provenance;
  const key = `${BUNDLE.endpoint}_${BUNDLE.target}`;
  const ab = REPORT[key]?.ablation || [];
  const seqOnly = ab.find(r => /SEQ only/.test(r.feature_set));
  const hyd = REPORT.hydrocephalus_grade_ge1?.audit;
  const hydMl = (REPORT.hydrocephalus_grade_ge1?.molecule_level || [])
    .slice().sort((a, b) => b.auc - a.auc)[0];
  const sev = (REPORT.thrombocytopenia_grade_ge2?.molecule_level || [])
    .slice().sort((a, b) => b.auc - a.auc);
  const sevBest = sev.find(r => !/Baseline/.test(r.model));
  const sevDummy = sev.find(r => /Baseline/.test(r.model));

  $('limitbox').innerHTML = `
    <ul class="tight">
      <li><strong>It ranks, it does not clear.</strong> At the stated operating point the
      model still misses a meaningful share of true positives. A low score is a reason to
      keep a candidate in the queue, never a reason to skip a platelet study.</li>
      <li><strong>${p.n_oligos} molecules is a small corpus.</strong> The honest unit of
      evidence is the molecule, not the row: ${p.n_rows} rows come from
      ${p.n_groups} distinct sequences. Fold-to-fold spread is wide for that reason, and the
      interval on every figure in the comparison table reflects it.</li>
      ${seqOnly ? `<li><strong>The sequence alone carries only part of the signal.</strong>
      Sequence descriptors on their own reach ROC-AUC ${fmt(seqOnly.roc_auc)}; the full model
      reaches ${fmt(p.oof_roc_auc)}. Chemistry and exposure context do real work, so a
      prediction with the context fields left at their defaults is weaker than one where you
      have described the actual study.</li>` : ''}
      <li><strong>Context is not a nuisance variable here.</strong> Clinical rows and animal
      rows carry different base rates of a platelet signal. The model uses that, which is
      correct for ranking within a setting and wrong for comparing across settings.</li>
      <li><strong>Grades are provisional.</strong> The corpus marks curated severity grades
      as provisional pending subject-matter review. If a grade is revised, the model must be
      refitted; the dataset commit is stamped at the top of this page.</li>
      ${sevBest ? `<li><strong>Severity is not predictable here at all.</strong> Moving the
      cut from any grade to moderate-or-severe (grade &ge;2) drops molecule-level
      discrimination to ${fmt(sevBest.auc)}
      (CI ${fmt(sevBest.auc_ci_lo, 2)}&ndash;${fmt(sevBest.auc_ci_hi, 2)})
      against ${fmt(sevDummy?.auc)} for chance. More tellingly it fails the permutation test:
      shuffling the outcome between molecules produces a mean ROC-AUC of 0.69 against the
      0.65 the real labels give, p = 0.76. Whatever grade &ge;2 ordering the model finds is
      not evidence of signal. This page predicts <em>whether</em> a platelet signal appears,
      never how severe it will be, and section 02 shows the grade &ge;2 table so that
      conclusion can be checked rather than taken on trust.</li>` : ''}
      ${hyd ? `<li><strong>Hydrocephalus is out of scope, and that is a finding.</strong> Only
      ${hyd.oligos_with_usable_sequence} of the ${hyd.oligos_total} curated molecules carry a
      usable sequence, and only ${hyd.groups_with_positive_ge1} of those ever show a positive
      event. Run through this identical pipeline it scores an apparent row-level ROC-AUC of
      0.87, which collapses to ${hydMl ? fmt(hydMl.auc) : '0.66'} at the molecule level with a
      confidence interval of
      ${hydMl ? `${fmt(hydMl.auc_ci_lo, 2)}&ndash;${fmt(hydMl.auc_ci_hi, 2)}` : '0.39&ndash;0.90'}
      &mdash; spanning from worse than chance to near-perfect. The permutation test cannot
      even be run on it: shuffling labels across ${hyd.groups_with_positive_ge1} positive
      molecules leaves folds with only one class in them, so there is no null to compare
      against. Twenty-one molecules cannot settle the question either way. No hydrocephalus
      predictor is offered here, and the 0.87 is shown in section 02 only as the evidence
      for refusing to offer one.</li>` : ''}
      <li><strong>No target-gene or off-target term.</strong> Hybridisation-dependent effects
      and the identity of the silenced transcript are not represented. Two molecules with the
      same chemistry and different targets get the same prediction.</li>
    </ul>`;
}

boot().catch(e => {
  document.getElementById('result').innerHTML =
    `<p style="color:var(--crit)">Could not load the model bundle: ${e.message}</p>`;
  console.error(e);
});
