/* روضة الدروس — مدقق التجويد (Hafs). A JavaScript port of the rule engine of HisnLabs Tajweed v2 (imam.py,
   Apache-2.0, https://huggingface.co/HisnLabs/tajweed-v2), over references precomputed with quran-transcript (MIT)
   for every ayah (tools/tajweed_refs.py). The model (worker.js) writes how the student pronounced; this compares it
   with how a correct Hafs recitation of the same words sounds and names each difference the way a teacher would. */
(function (G) {
  "use strict";
  const LONG = { "ا": 1, "ۥ": 1, "ۦ": 1 }, HARAKAT = { "َ": 1, "ُ": 1, "ِ": 1 }, ONSET = 3;
  const isLong = c => !!LONG[c], isHar = c => !!HARAKAT[c];
  const MADD = {
    NormalMaddRule: [[2], "المد الطبيعي"], MonfaselMaddRule: [[2, 4, 5], "المد المنفصل"], MottaselMaddRule: [[4, 5, 6], "المد المتصل"],
    MottaselMaddPauseRule: [[4, 5, 6], "المد المتصل وقفًا"], LazemMaddRule: [[6], "المد اللازم"], AaredMaddRule: [[2, 4, 6], "المد العارض للسكون"],
    LeenMaddRule: [[2, 4, 6], "مد اللين"], BadalMadd: [[2], "مد البدل"], LeenHamzaMadd: [[4, 6], "مد اللين المهموز"]
  };
  const TIME_SIX = 8.3, TIME_FIVE = 7.0;
  const CNT = { 2: "حركتان", 3: "ثلاث حركات", 4: "أربع حركات", 5: "خمس حركات", 6: "ست حركات" };
  const counts = n => n ? (CNT[n] || n + " حركات") : "بلا مد";
  const VOWEL = { "َ": "فتحة", "ُ": "ضمة", "ِ": "كسرة" };
  const MSG = {
    madd_short: k => `${k.name}: ${k.heard} بدل ${k.want}`, madd_long: k => `${k.name}: ${k.heard} بدل ${k.want}`,
    madd_missing: k => `${k.name}: المد محذوف`, madd_added: () => "مد زائد في غير موضعه",
    madd_uneven: k => `${k.name}: سوِّ بين المدود (${k.lens})`,
    ghunnah_short: () => "الغنة ناقصة: أطِل الغنة حركتين", ikhfa_izhar: () => "إخفاء: أظهرتَ النون، والصواب إخفاؤها مع الغنة",
    ikhfa_short: () => "إخفاء: الغنة قصيرة", iqlab_missed: () => "إقلاب: تُقلب النون ميمًا مخفاة مع الغنة",
    idgham_missed: k => `إدغام: أظهرتَ النون، والصواب إدغامها في ${k.letter}`, idgham_ghunnah_short: () => "إدغام بغنة: الغنة ناقصة",
    shadda_missing: k => `الشدة على ${k.letter} غير ظاهرة`, qalqalah_missing: k => `القلقلة غير ظاهرة على ${k.letter}`,
    letter: k => `نطقتَ ${k.heard} بدل ${k.want}`, vowel: k => `الحركة: ${k.heard} بدل ${k.want}`,
    dropped: k => `سقط حرف: ${k.want}`, added: k => `زيادة: ${k.heard}`, word_missing: () => "لم تُقرأ هذه الكلمة"
  };

  /* ---------- Levenshtein editops / opcodes, with the backtrace order of python-Levenshtein ---------- */
  function dist(a, b) {
    const n = b.length; let p = new Int32Array(n + 1), c = new Int32Array(n + 1);
    for (let j = 0; j <= n; j++) p[j] = j;
    for (let i = 1; i <= a.length; i++) { c[0] = i; const ai = a[i - 1]; for (let j = 1; j <= n; j++) { const x = p[j - 1] + (ai === b[j - 1] ? 0 : 1), y = p[j] + 1, z = c[j - 1] + 1; c[j] = x < y ? (x < z ? x : z) : (y < z ? y : z) } const t = p; p = c; c = t }
    return p[n];
  }
  function editops(A, B) {
    // as rapidfuzz / python-Levenshtein: the common prefix and suffix are left out, then the backtrace prefers
    // a deletion, then an insertion, then the diagonal
    let p = 0; while (p < A.length && p < B.length && A[p] === B[p]) p++;
    let q = 0; while (q < A.length - p && q < B.length - p && A[A.length - 1 - q] === B[B.length - 1 - q]) q++;
    const a = A.slice(p, A.length - q), b = B.slice(p, B.length - q);
    const m = a.length, n = b.length, W = n + 1, D = new Int32Array((m + 1) * W);
    for (let i = 0; i <= m; i++) D[i * W] = i; for (let j = 0; j <= n; j++) D[j] = j;
    for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) {
      const x = D[(i - 1) * W + j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1), y = D[(i - 1) * W + j] + 1, z = D[i * W + j - 1] + 1;
      D[i * W + j] = Math.min(x, y, z);
    }
    const ops = []; let i = m, j = n;
    while (i && j) {
      if (D[i * W + j] - D[(i - 1) * W + j] === 1) { i--; ops.push(["delete", i + p, j + p]); continue }
      j--;
      if (j && D[i * W + j] - D[(i - 1) * W + j] === -1) { ops.push(["insert", i + p, j + p]); continue }
      i--;
      if (a[i] !== b[j]) ops.push(["replace", i + p, j + p]);
    }
    while (i) { i--; ops.push(["delete", i + p, j + p]) }
    while (j) { j--; ops.push(["insert", i + p, j + p]) }
    return ops.reverse();
  }
  function opcodes(a, b) {
    const E = editops(a, b), out = []; let i = 0, j = 0, k = 0;
    while (k < E.length) {
      const [t, si, dj] = E[k];
      if (si > i || dj > j) { out.push(["equal", i, si, j, dj]); i = si; j = dj }
      let i2 = i, j2 = j;
      while (k < E.length && E[k][0] === t && E[k][1] === i2 && E[k][2] === j2) {
        if (t === "delete") i2++; else if (t === "insert") j2++; else { i2++; j2++ }
        k++;
      }
      out.push([t, i, i2, j, j2]); i = i2; j = j2;
    }
    if (i < a.length || j < b.length) out.push(["equal", i, a.length, j, b.length]);
    return out;
  }

  /* ---------- references: compose a breath from the precomputed forms ---------- */
  function unitsOf(arr, off, w) { return (arr || []).map(u => ({ s: u[0] + off, e: u[1] + off, kind: u[2], golden: u[3], allowed: u[4] ? u[4].split("").map(Number) : [], rule: u[5], char: u[6], word: w })) }
  /* W: the passage words [{A: ayah object, k: index in ayah, last: bool, first: bool, next: bool (a next ayah exists), prev: bool}]
     form of word g in a breath [a, b): start / stop / alone / in context (joined to the neighbouring ayah when needed) */
  function wordForm(W, g, a, b, open) {
    const x = W[g], A = x.A, k = x.k, n = A.b.length, isS = g === a && !(open && open.s), isE = g === b - 1 && !(open && open.e);
    const ctx = () => { const lo = A.b[k], hi = k + 1 < n ? A.b[k + 1] : A.p.length; return [A.p.slice(lo, hi), A.u.filter(u => u[0] >= lo && u[0] < hi).map(u => [u[0] - lo, u[1] - lo].concat(u.slice(2)))] };
    if (isS && isE) return A.O ? A.O[k] : ctx();
    if (isS) { if (k === n - 1) return A.LS || A.O[k]; return k === 0 ? ctx() : (A.B[k] || ctx()) }   // the breath runs on
    if (isE) { if (k === 0) return A.FE || A.O[0]; return k === n - 1 ? ctx() : (A.S[k] || ctx()) }    // the breath came from before
    if (k === n - 1 && k > 0 && A.L) return A.L;
    if (k === 0 && A.F) return A.F;
    if (k === n - 1 && A.L) return A.L;
    return ctx();
  }
  function breath(W, a, b, open) {
    let ph = "", spans = [], units = [];
    for (let g = a; g < b; g++) {
      const [s, u] = wordForm(W, g, a, b, open); const o = ph.length;
      spans.push([o, o + s.length]); units = units.concat(unitsOf(u, o, g - a)); ph += s;
    }
    return { words: W.slice(a, b).map((x, i) => a + i), phonemes: ph, spans, units, ends: [b - a - 1] };
  }
  function join(parts) {
    const R = { words: [], phonemes: "", spans: [], units: [], ends: [] };
    for (const r of parts) {
      const o = R.phonemes.length, w0 = R.words.length;
      R.words = R.words.concat(r.words); R.spans = R.spans.concat(r.spans.map(([x, y]) => [x + o, y + o]));
      R.units = R.units.concat(r.units.map(u => Object.assign({}, u, { s: u.s + o, e: u.e + o, word: u.word + w0 })));
      R.phonemes += r.phonemes; R.ends.push(R.words.length - 1);
    }
    return R;
  }
  /* imam.recited: where the reciter stopped and started again inside one recording */
  /* open: {s, e} — the recording was cut where the reciter may not have stopped: that end is read joined (wasl) */
  function recited(W, a, b, heard, open, back = 4, margin = 3) {
    const cache = {}; const ref = (x, y) => cache[x + ":" + y] || (cache[x + ":" + y] = breath(W, x, y, open ? { s: !!open.s && x === a, e: !!open.e && y === b } : null));
    const cost = phr => dist(phr.map(([x, y]) => ref(x, y).phonemes).join(""), heard);
    let phr = [[a, b]], best = cost(phr);
    for (let it = 0; it < 6; it++) {
      let bc = Infinity, bp = null;
      for (let i = 0; i < phr.length; i++) {
        const [x, y] = phr[i];
        for (let k = x + 1; k < y; k++) for (let j = Math.max(x + 1, k - back); j <= k; j++) {
          const c = phr.slice(0, i).concat([[x, k], [j, y]], phr.slice(i + 1)); const v = cost(c);
          if (v < bc) { bc = v; bp = c }
        }
      }
      if (!bp || bc > best - margin) break; best = bc; phr = bp;
    }
    return join(phr.map(([x, y]) => ref(x, y)));
  }

  /* ---------- imam.listen ---------- */
  function boundaries(ref, heard) {
    const b = new Array(ref.length + 1).fill(0);
    for (const [, i1, i2, j1, j2] of opcodes(ref, heard)) for (let k = i1; k <= i2; k++) b[k] = j1 + (i2 > i1 ? Math.round((k - i1) * (j2 - j1) / (i2 - i1)) : 0);
    b[ref.length] = heard.length; return b;
  }
  function run(h, a, b, c) {
    let k = -1; for (let x = a; x < b; x++) if (h[x] === c) { k = x; break }
    if (k < 0) return [0, a, a];
    let s = k, e = k; while (s > 0 && h[s - 1] === c) s--; while (e < h.length && h[e] === c) e++;
    return [e - s, s, e];
  }
  function dur(h, times, s, e) { const a = s && isHar(h[s - 1]) ? times[s - 1] : times[s]; return Math.max(0, times[Math.min(e, times.length - 1)] - a) }
  function tempoOf(ref, h, b, times, tempo) {
    if (!times || times.length !== h.length + 1) return null;
    const ends = new Set(ref.ends && ref.ends.length ? ref.ends : [ref.words.length - 1]); let nat = [];
    for (const u of ref.units) if (u.kind === "madd" && u.rule === "NormalMaddRule" && !ends.has(u.word)) {
      const [n, s, e] = run(h, Math.max(0, b[u.s] - 1), Math.min(h.length, b[u.e] + 1), u.char);
      if (n >= 1 && n <= 3) nat.push(dur(h, times, s, e));
    }
    nat = nat.filter(d => d > 0.08 && d < 2.0);
    if (tempo) { tempo.push(...nat); if (tempo.length > 40) tempo.splice(0, tempo.length - 40) }
    const src = nat.length >= 2 ? nat : (tempo && tempo.length >= 3 ? tempo : []);
    if (!src.length) return null; const srt = src.slice().sort((x, y) => x - y); return srt[Math.floor(srt.length / 2)] / 2;
  }
  function stripLen(s) { let o = ""; for (const c of s) { if (o && o[o.length - 1] === c) continue; o += c } return [...o].filter(c => !isLong(c) && !"ںڇ۾".includes(c)).join("") }

  function listen(ref, heard, opt) {
    opt = opt || {}; const probs = opt.probs, minP = opt.minProb ?? 0.3, jaliP = opt.minProbJali ?? 0.7, times = opt.times;
    heard = heard.replace(/ /g, ""); const P = ref.phonemes, b = boundaries(P, heard);
    const notes = ref.words.map(() => []), covered = new Array(P.length).fill(false); let pos = 0, span = [0, 0];
    const unsure = (hs, he, thr) => { if (!probs) return false; const seg = probs.slice(Math.max(0, hs - 1), Math.min(probs.length, he + 1)); return seg.length > 0 && Math.min(...seg) < (thr ?? minP) };
    const add = (w, rule, sev, kind, k) => { if (unsure(span[0], span[1])) return; notes[w].push({ rule, severity: sev, pos, msg: MSG[kind](k || {}) }) };
    const moreNun = (u, hs, he) => (heard.slice(Math.max(0, hs - 2), he).split("ن").length - 1) > (P.slice(Math.max(0, u.s - 2), u.e).split("ن").length - 1);
    const maddSeen = {}, maddHeard = ref.words.map(() => []); const unit = tempoOf(ref, heard, b, times, opt.tempo);
    for (const u of ref.units) {
      for (let x = u.s; x < u.e; x++) covered[x] = true;
      const hs = b[u.s], he = b[u.e]; pos = u.s; span = [hs, he];
      if (u.kind === "madd") {
        let [n, rs, re] = run(heard, Math.max(0, hs - 1), Math.min(heard.length, he + 1), u.char);
        if (u.rule.startsWith("Leen") && n > 0) n += 1;
        const sym = n; const allowed = u.allowed; let shown = n ? (n <= 3 ? 2 : n <= 5 ? 4 : 6) : 0;
        if (unit && (n === 4 || n === 5)) { const tc = dur(heard, times, rs, re) / unit; n = tc >= TIME_SIX ? 6 : tc >= TIME_FIVE ? 5 : 4; shown = tc >= TIME_SIX ? 6 : 4 }
        const M = MADD[u.rule] || [allowed, u.rule]; const near = allowed.length ? allowed.reduce((p, a) => Math.abs(a - n) < Math.abs(p - n) ? a : p) : n;
        (maddSeen[u.rule] = maddSeen[u.rule] || []).push([u.word, sym]);
        if (shown && u.rule !== "NormalMaddRule") maddHeard[u.word].push({ rule: u.rule, heard: shown, name: M[1] });
        if (n === 0 && !u.rule.startsWith("Leen")) add(u.word, u.rule, "jali", "madd_missing", { name: M[1] });
        else if (Math.abs(n - near) > 1 && !unsure(hs, he)) {
          const want = allowed.includes(u.golden) ? u.golden : near;
          notes[u.word].push({ rule: u.rule, severity: "khafi", pos: u.s, msg: MSG[n > near ? "madd_long" : "madd_short"]({ name: M[1], heard: counts(n), want: counts(want) }) });
        }
      } else if (u.kind === "qalqalah") {
        if (!heard.slice(Math.max(0, hs - 1), he + 1).includes("ڇ")) add(u.word, "qalqalah", "khafi", "qalqalah_missing", { letter: u.s ? P[u.s - 1] : "" });
      } else if (u.kind === "ikhfa") {
        const [n] = run(heard, hs, Math.max(he, hs + 1), "ں");
        if (n === 0 && heard.slice(hs, he + 1).includes("ن")) add(u.word, "ikhfa", "khafi", "ikhfa_izhar");
        else if (n && n < u.golden - 1) add(u.word, "ikhfa", "khafi", "ikhfa_short");
      } else if (u.kind === "iqlab") {
        if (!heard.slice(Math.max(0, hs - 1), he + 1).includes("۾")) add(u.word, "iqlab", "khafi", "iqlab_missed");
      } else if (u.kind === "ghunnah" || u.kind === "idgham_ghunnah") {
        const [n] = run(heard, Math.max(0, hs - 1), Math.min(heard.length, he + 1), u.char);
        if (u.kind === "idgham_ghunnah" && u.char !== "ن" && moreNun(u, hs, he)) add(u.word, "idgham", "khafi", "idgham_missed", { letter: u.char });
        else if (n < u.golden) add(u.word, u.kind, "khafi", u.kind === "ghunnah" ? "ghunnah_short" : "idgham_ghunnah_short");
      } else if (u.kind === "shadda" || u.kind === "idgham") {
        const [n] = run(heard, Math.max(0, hs - 1), Math.min(heard.length, he + 1), u.char);
        if (u.kind === "idgham" && moreNun(u, hs, he)) add(u.word, "idgham", "khafi", "idgham_missed", { letter: u.char });
        else if (n === 1) add(u.word, "shadda", "jali", "shadda_missing", { letter: u.char });
      }
    }
    const wordAt = i => { for (let k = 0; k < ref.spans.length; k++) { const [a, z] = ref.spans[k]; if (a <= i && i < z) return k } return ref.words.length - 1 };
    for (const [tag, i1, i2, j1, j2] of opcodes(P, heard)) {
      if (tag === "equal") continue;
      const exp = P.slice(i1, i2), got = heard.slice(j1, j2);
      if (i2 > i1 && covered.slice(i1, i2).every(Boolean) && (!got || [...got].every(c => exp.includes(c) || isLong(c) || "ڇں۾نم".includes(c)))) continue;
      if (tag === "insert" && ref.units.some(u => u.kind === "madd" && u.s <= i1 && i1 <= u.e && [...got].every(c => c === u.char))) continue;
      const w = wordAt(i1); pos = i1; span = [j1, j2];
      if (i1 < ONSET) continue;
      const ec = stripLen(exp), gc = stripLen(got);
      if (ec === gc) continue;
      if (unsure(j1, j2, jaliP)) continue;
      if (tag === "replace" && ec.length === 1 && gc.length === 1 && isHar(ec) && isHar(gc)) notes[w].push({ rule: "vowel", severity: "jali", pos: i1, msg: MSG.vowel({ want: VOWEL[ec], heard: VOWEL[gc] }) });
      else if (tag === "replace") add(w, "letter", "jali", "letter", { want: exp, heard: got });
      else if (tag === "delete") { if ([...exp].every(c => isLong(c) || isHar(c)) && exp.length === 1) continue; add(w, "dropped", "jali", "dropped", { want: exp }) }
      else if (tag === "insert") {
        if (i1 === 0 || i1 === P.length) continue;
        if ([...got].every(isLong)) { if (got.length >= 2) add(w, "madd_added", "khafi", "madd_added"); continue }
        if (got.length === 1 && isHar(got)) continue;
        add(w, "added", "jali", "added", { heard: got });
      }
    }
    ref.spans.forEach(([a, z], k) => { if (z > a && b[z] - b[a] <= Math.max(0, Math.floor((z - a) / 4))) notes[k] = [{ rule: "word", severity: "jali", pos: a, msg: MSG.word_missing() }] });
    for (const rule of ["MonfaselMaddRule", "MottaselMaddRule", "AaredMaddRule", "BadalMadd"]) {
      const seen = maddSeen[rule]; if (!seen || seen.length < 2) continue;
      const lens = seen.map(x => x[1]).filter(Boolean); if (!lens.length || Math.max(...lens) - Math.min(...lens) < 2) continue;
      const avg = Math.round(lens.reduce((p, x) => p + x, 0) / lens.length); let wb = seen[0];
      for (const x of seen) if (Math.abs(x[1] - avg) > Math.abs(wb[1] - avg)) wb = x;
      notes[wb[0]].push({ rule: rule + ":uneven", severity: "khafi", pos: null, msg: MSG.madd_uneven({ name: MADD[rule][1], lens: lens.join(" / ") }) });
    }
    return ref.words.map((g, k) => ({ g, stop: (ref.ends || []).slice(0, -1).includes(k), ok: !notes[k].length, jali: notes[k].some(n => n.severity === "jali"), missing: notes[k].some(n => n.rule === "word"), notes: notes[k], madd: maddHeard[k] }));
  }

  /* ---------- where in the passage a recording is: phoneme alignment with a free start (near the pointer) and end ---------- */
  function locate(W, ptr, heard, opt) {
    opt = opt || {}; const back = opt.back ?? 12, fwd = opt.fwd ?? 10, H = stripLen(heard); if (!H.length) return null;
    const g0 = Math.max(0, ptr - back), gEnd = Math.min(W.length, ptr + fwd + Math.ceil(H.length / 3) + 6);
    let S = "", starts = [], ends = [];
    for (let g = g0; g < gEnd; g++) { const f = stripLen(wordForm(W, g, -1, -2)[0]); starts.push(S.length); S += f; ends.push(S.length) }
    const n = H.length, m = S.length, INF = 1e9, Wd = m + 1, D = new Float64Array((n + 1) * Wd).fill(INF), Bk = new Int32Array((n + 1) * Wd).fill(-1);
    starts.forEach((s, i) => { const g = g0 + i; const pen = g < ptr ? 0.3 * (ptr - g) : 1.5 * (g - ptr); if (pen < D[s]) { D[s] = pen; Bk[s] = s } });
    for (let j = 1; j <= m; j++) if (D[j - 1] + 1 < D[j]) { D[j] = D[j - 1] + 1; Bk[j] = Bk[j - 1] }
    for (let i = 1; i <= n; i++) {
      const hi = H[i - 1];
      for (let j = 0; j <= m; j++) {
        let best = D[(i - 1) * Wd + j] + 1, bk = Bk[(i - 1) * Wd + j];
        if (j > 0) {
          const x = D[(i - 1) * Wd + j - 1] + (hi === S[j - 1] ? 0 : 1); if (x < best) { best = x; bk = Bk[(i - 1) * Wd + j - 1] }
          const y = D[i * Wd + j - 1] + 1; if (y < best) { best = y; bk = Bk[i * Wd + j - 1] }
        }
        D[i * Wd + j] = best; Bk[i * Wd + j] = bk;
      }
    }
    let bc = INF, bj = -1; ends.forEach(e => { const v = D[n * Wd + e]; if (v < bc) { bc = v; bj = e } });
    if (bj < 0) return null;
    const s0 = Bk[n * Wd + bj], a = g0 + starts.indexOf(s0), b = g0 + ends.indexOf(bj) + 1;
    return { a, b: Math.max(a + 1, b), cost: bc, rate: bc / Math.max(1, n) };
  }

  G.TJW = { PH: ["ء","ب","ت","ث","ج","ح","خ","د","ذ","ر","ز","س","ش","ص","ض","ط","ظ","ع","غ","ف","ق","ك","ل","م","ن","ه","و","ي","ا","ۦ","ۥ","َ","ُ","ِ","۪","ـ","ٲ","ڇ","ں","۾","ۜ","ؙ"], listen, recited, breath, join, locate, opcodes, editops, stripLen, dist, wordForm };
})(typeof self !== "undefined" ? self : this);
