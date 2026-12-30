/* Feature construction + model inference, in the browser.
 *
 * This is a line-for-line port of src/features.py and src/verify_bundle.py.
 * Fidelity is not assumed: index.html runs the reference vectors shipped in
 * selftest.json through this code on load and shows the result. If the badge
 * does not read PASS, the page is not reproducing the validated model.
 */

export const BASES = ['A', 'C', 'G', 'T'];
export const DINUCS = [];
for (const a of BASES) for (const b of BASES) DINUCS.push(a + b);

const ABSENT = new Set(['TBD', 'NA', 'N/A', 'NOT_REPORTED', 'NOT_APPLICABLE',
  'UNKNOWN', '', 'NONE']);

export function cleanSeq(s) {
  if (s == null) return null;
  let q = String(s).trim().toUpperCase().replace(/ /g, '').replace(/-/g, '');
  if (ABSENT.has(q)) return null;
  q = q.replace(/U/g, 'T');
  return /^[ACGT]{8,}$/.test(q) ? q : null;
}

function maxRun(seq, base) {
  let best = 0, i = 0;
  while (i < seq.length) {
    let j = i;
    while (j < seq.length && seq[j] === seq[i]) j++;
    if (base === undefined || seq[i] === base) best = Math.max(best, j - i);
    i = j;
  }
  return best;
}

function countOverlap(seq, pat) {
  let n = 0;
  for (let i = 0; i + pat.length <= seq.length; i++) {
    if (seq.substr(i, pat.length) === pat) n++;
  }
  return n;
}

function countChar(seq, c) {
  let n = 0;
  for (const ch of seq) if (ch === c) n++;
  return n;
}

export function seqFeatures(seq) {
  const n = seq.length;
  const f = { seq_length: n };
  for (const b of BASES) f['frac_' + b] = countChar(seq, b) / n;
  const nC = countChar(seq, 'C'), nG = countChar(seq, 'G');
  f.frac_GC = (nG + nC) / n;
  f.frac_purine = (countChar(seq, 'A') + nG) / n;

  const cpg = countOverlap(seq, 'CG');
  f.cpg_count = cpg;
  f.cpg_density = cpg / Math.max(n - 1, 1);
  const exp = (nC * nG) / n;
  f.cpg_obs_exp = exp > 0 ? cpg / exp : 0;

  f.g_run_max = maxRun(seq, 'G');
  f.gggg_count = countOverlap(seq, 'GGGG');
  f.ggg_count = countOverlap(seq, 'GGG');
  f.homopolymer_max = maxRun(seq);

  const tot = Math.max(n - 1, 1);
  const dnCount = {};
  for (let i = 0; i < n - 1; i++) {
    const d = seq.substr(i, 2);
    dnCount[d] = (dnCount[d] || 0) + 1;
  }
  for (const d of DINUCS) f['dn_' + d] = (dnCount[d] || 0) / tot;

  let g5 = 0, g3 = 0;
  for (const c of seq.slice(0, 5)) if (c === 'G' || c === 'C') g5++;
  for (const c of seq.slice(-5)) if (c === 'G' || c === 'C') g3++;
  f.end5_GC = g5 / 5;
  f.end3_GC = g3 / 5;

  if (n < 14) {
    f.tm_est = 2 * (countChar(seq, 'A') + countChar(seq, 'T')) + 4 * (nG + nC);
  } else {
    f.tm_est = 64.9 + 41 * ((nG + nC) - 16.4) / n;
  }

  let ent = 0;
  for (const b of BASES) {
    const p = countChar(seq, b) / n;
    if (p > 0) ent -= p * Math.log2(p);
  }
  f.seq_entropy = ent;
  return f;
}

const SUGAR_FLAGS = {
  sug_MOE: /MOE|METHOXYETHYL/,
  sug_LNA: /\bLNA\b|LOCKED/,
  sug_cEt: /CET|CONSTRAINED ETHYL/,
  sug_OMe: /2'?-?O-?ME\b|OME|METHYL/,
  sug_2F: /2'?-?F\b|FLUORO/,
  sug_DNA: /\bDNA\b|DEOXY/,
  sug_RNA: /\bRNA\b/,
  sug_PMO: /PMO|MORPHOLINO/,
  sug_tcDNA: /TCDNA|TRICYCLO/,
};

export function chemFeatures(inp) {
  const f = {};
  const txt = [inp.sugar_modifications, inp.modification_pattern, inp.gapmer_design,
    inp.notes].filter(Boolean).join(' ').toUpperCase();
  let nflag = 0;
  for (const [k, re] of Object.entries(SUGAR_FLAGS)) {
    f[k] = re.test(txt) ? 1 : 0;
    nflag += f[k];
  }
  f.sug_n_distinct = nflag;

  const psm = String(inp.ps_count ?? '').match(/\d+/);
  f.ps_count_num = psm ? parseFloat(psm[0]) : NaN;

  const gd = String(inp.gapmer_design ?? '');
  const gm = gd.match(/(\d+)\s*-\s*(\d+)\s*-\s*(\d+)/);
  if (gm) {
    const w5 = +gm[1], gap = +gm[2], w3 = +gm[3];
    f.gap_wing5 = w5; f.gap_core = gap; f.gap_wing3 = w3;
    f.gap_is_gapmer = 1; f.gap_symmetric = w5 === w3 ? 1 : 0;
  } else {
    f.gap_wing5 = NaN; f.gap_core = NaN; f.gap_wing3 = NaN;
    f.gap_is_gapmer = 0; f.gap_symmetric = NaN;
  }

  const conj = String(inp.conjugate ?? '').toUpperCase();
  f.conj_galnac = conj.includes('GALNAC') ? 1 : 0;
  f.conj_any = (!ABSENT.has(conj.trim()) && conj.trim() !== '') ? 1 : 0;

  const lm = String(inp.length_nt ?? '').match(/\d+/);
  f.length_nt_declared = lm ? parseFloat(lm[0]) : NaN;
  return f;
}

const DUR_UNITS = [
  ['minutes', 1 / 1440], ['minute', 1 / 1440], ['min', 1 / 1440],
  ['months', 30.44], ['month', 30.44], ['mo', 30.44],
  ['weeks', 7], ['week', 7], ['wk', 7],
  ['years', 365.25], ['year', 365.25],
  ['hours', 1 / 24], ['hour', 1 / 24], ['hr', 1 / 24],
  ['days', 1], ['day', 1],
  ['d', 1], ['h', 1 / 24], ['w', 7], ['m', 30.44], ['y', 365.25],
];

export function parseDurationDays(s) {
  const q = String(s ?? '').trim().toLowerCase();
  if (q === '' || ABSENT.has(q.toUpperCase())) return NaN;
  const m = q.match(/(\d+(?:\.\d+)?)\s*([a-z]+)/);
  if (!m) {
    const m2 = q.match(/(\d+(?:\.\d+)?)/);
    return m2 ? parseFloat(m2[1]) : NaN;
  }
  const val = parseFloat(m[1]), unit = m[2];
  for (const [k, mult] of DUR_UNITS) if (unit.startsWith(k)) return val * mult;
  return NaN;
}

export function parseDose(value, unit) {
  const v = String(value ?? '').trim();
  if (v === '' || ABSENT.has(v.toUpperCase())) return [NaN, 'absent'];
  const m = v.replace(/,/g, '').match(/(\d+(?:\.\d+)?)/);
  if (!m) return [NaN, 'absent'];
  const d = parseFloat(m[1]);
  const u = String(unit ?? '').trim().toLowerCase();
  // Order matters, as in features.py: "mg/m2" also contains "mg", "nm" also ends in "m".
  let cls;
  if (/mg\s*\/\s*kg/.test(u)) cls = 'mg_per_kg';
  else if (/mg\s*\/\s*m/.test(u)) cls = 'mg_per_m2';
  else if (/\bnm\b|nmol|nanomolar/.test(u)) cls = 'nanomolar';
  else if (/\bu\s*m\b|µm|μm|umol|micromol/.test(u)) cls = 'micromolar';
  else if (/\bmg\b/.test(u)) cls = 'mg';
  else cls = 'other';
  return [d > 0 ? Math.log10(d) : NaN, cls];
}

/* Categorical one-hot. Mirrors build_dataset._cat: the training level set is
 * recoverable from feature_names, anything unseen folds into <prefix>_OTHER. */
export function setCategorical(vec, names, prefix, raw) {
  let v = String(raw ?? '').trim().toUpperCase();
  if (ABSENT.has(v)) v = 'ABSENT';
  const direct = prefix + '_' + v;
  const target = names.includes(direct) ? direct : prefix + '_OTHER';
  const i = names.indexOf(target);
  if (i >= 0) vec[i] = 1;
  return target;
}

/* ------------------------------------------------------------- inference */

function applyPre(bundle, x) {
  const out = x.slice();
  const pre = bundle.preprocess || {};
  if (pre.impute_median) {
    for (let i = 0; i < out.length; i++) {
      if (!Number.isFinite(out[i])) out[i] = pre.impute_median[i];
    }
  }
  if (pre.scale_mean) {
    for (let i = 0; i < out.length; i++) {
      out[i] = (out[i] - pre.scale_mean[i]) / pre.scale_std[i];
    }
  }
  return out;
}

function treePred(t, x) {
  let i = 0;
  while (t.l[i] !== -1 && t.f[i] >= 0) {
    i = x[t.f[i]] <= t.t[i] ? t.l[i] : t.r[i];
  }
  return t.v[i];
}

const sigmoid = z => 1 / (1 + Math.exp(-z));

export function rawScore(bundle, x) {
  const m = bundle.model;
  if (m.type === 'linear') {
    let z = m.intercept;
    for (let i = 0; i < m.coef.length; i++) z += m.coef[i] * x[i];
    return sigmoid(z);
  }
  if (m.type === 'forest_avg') {
    let s = 0;
    for (const t of m.trees) s += treePred(t, x);
    return s / m.trees.length;
  }
  if (m.type === 'gb_logit') {
    let z = m.base_score;
    for (const t of m.trees) z += m.lr * treePred(t, x);
    return sigmoid(z);
  }
  if (m.type === 'lgbm') {
    let z = m.base_score || 0;
    for (const t of m.trees) z += treePred(t, x);
    return sigmoid(z);
  }
  if (m.type === 'svm_rbf') {
    let dec = m.intercept;
    for (let j = 0; j < m.support_vectors.length; j++) {
      const sv = m.support_vectors[j];
      let d2 = 0;
      for (let i = 0; i < sv.length; i++) { const t = x[i] - sv[i]; d2 += t * t; }
      dec += m.dual_coef[j] * Math.exp(-m.gamma * d2);
    }
    return 1 / (1 + Math.exp(m.probA * dec + m.probB));
  }
  if (m.type === 'knn') {
    const d = [];
    for (let j = 0; j < m.train_X.length; j++) {
      const tr = m.train_X[j];
      let s = 0;
      for (let i = 0; i < tr.length; i++) { const t = x[i] - tr[i]; s += t * t; }
      d.push([Math.sqrt(s), j]);
    }
    d.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    let num = 0, den = 0;
    for (let i = 0; i < m.k; i++) {
      const [dist, j] = d[i];
      const w = m.weights === 'distance'
        ? (dist === 0 ? 1e12 : 1 / Math.max(dist, 1e-12)) : 1;
      den += w;
      if (m.train_y[j] === 1) num += w;
    }
    return num / den;
  }
  throw new Error('unknown model type ' + m.type);
}

export function calibrate(bundle, p) {
  const c = bundle.calibration;
  if (!c) return p;
  const { x, y } = c;
  if (p <= x[0]) return y[0];
  if (p >= x[x.length - 1]) return y[y.length - 1];
  let lo = 0, hi = x.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (x[mid] <= p) lo = mid; else hi = mid;
  }
  const span = x[hi] - x[lo];
  const t = span > 0 ? (p - x[lo]) / span : 0;
  return y[lo] + t * (y[hi] - y[lo]);
}

export function predict(bundle, rawVec) {
  const x = applyPre(bundle, rawVec);
  const r = rawScore(bundle, x);
  return { raw: r, calibrated: calibrate(bundle, r) };
}

/* ------------------------------------------------- applicability domain */

export function domainCheck(bundle, rawVec, seq) {
  const d = bundle.domain || {};
  const names = bundle.feature_names;
  const reasons = [];

  if (d.length_range && seq) {
    const [lo, hi] = d.length_range;
    if (seq.length < lo || seq.length > hi) {
      reasons.push(`it is ${seq.length} nt long; every molecule in the data is `
        + `${lo}\u2013${hi} nt`);
    }
  }

  let nOut = 0;
  const outside = [];
  for (let i = 0; i < names.length; i++) {
    const n = names[i], v = rawVec[i];
    if (!Number.isFinite(v)) continue;
    const p01 = d.feature_p01?.[n], p99 = d.feature_p99?.[n];
    if (p01 === undefined || p99 === undefined) continue;
    if (v < p01 || v > p99) { nOut++; if (outside.length < 6) outside.push(n); }
  }

  let nearest = null;
  if (seq && d.train_sequences) {
    let best = -1, bestSeq = null;
    for (const s of d.train_sequences) {
      const sim = similarity(seq, s);
      if (sim > best) { best = sim; bestSeq = s; }
    }
    nearest = { similarity: best, sequence: bestSeq };
    if (best < 0.45) reasons.push(
      `no sequence in the data looks much like it \u2014 the closest shares only `
      + `${(best * 100).toFixed(0)}% of its short base runs`);
  }

  if (nOut >= 8) reasons.push(
    `${nOut} of its measured properties fall outside the range covered by the data`);

  return {
    inDomain: reasons.length === 0,
    reasons,
    nOutside: nOut,
    outsideExamples: outside,
    nearest,
  };
}

/* Jaccard over 4-mers: a blunt but honest nearest-neighbour measure. */
export function similarity(a, b) {
  const k = 4;
  const A = new Set(), B = new Set();
  for (let i = 0; i + k <= a.length; i++) A.add(a.substr(i, k));
  for (let i = 0; i + k <= b.length; i++) B.add(b.substr(i, k));
  if (!A.size || !B.size) return 0;
  let inter = 0;
  for (const s of A) if (B.has(s)) inter++;
  return inter / (A.size + B.size - inter);
}
