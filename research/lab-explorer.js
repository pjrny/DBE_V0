/* DBE Observatory · paper explorer.
 * Client-side filter / group / sort over catalog.json + reviews.json + catalog runs.
 * Everything here is derived in the browser. No data file is written.
 * Harvest gauges (importance / confidence / popularity) are ingest metadata, never C/T/D/A.
 */
(function () {
  "use strict";
  const STATE_KEY = "dbe-lab-explorer-v1";
  const VIEWS_KEY = "dbe-lab-views-v1";
  const PAGE = 60;          // rows rendered per "page" (ungrouped)
  const GROUP_PAGE = 20;    // rows rendered per group before "show more"
  const DAY = 864e5;

  const h = (s) => String(s ?? "")
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  // lab.js owns the data (top-level let bindings) and hands it over through Explorer.connect().
  let CTX = () => ({});
  const G = (name) => CTX()[name];
  const uniq = (a) => Array.from(new Set(a));
  const day = (s) => String(s || "").slice(0, 10);
  const addDays = (d, n) => new Date(Date.parse(d + "T12:00:00Z") + n * DAY).toISOString().slice(0, 10);

  /* ---------------- derived index ---------------- */
  const X = { runs: [], latest: null, anchor: "", rows: [], byId: new Map(), fields: {}, built: false };

  function prNum(url) { const m = String(url || "").match(/pull\/(\d+)/); return m ? "#" + m[1] : ""; }
  function parseMisses(card) {
    if (!card) return [];
    const out = [];
    const ag = String(card.autoGate || "");
    if (/^miss/i.test(ag)) (ag.match(/A\d/g) || []).forEach((a) => out.push(a));
    else if (!ag) {
      // Older cards carry no autoGate string. Use the same autoGate() the Daily tab uses, plus any
      // "A# miss" written in whyQueued, so the filter never calls a card passed that the Daily tab blocks.
      const gate = G("autoGate");
      if (typeof gate === "function") (gate(card).misses || []).forEach((a) => out.push(a));
      if (card.whyQueued) (String(card.whyQueued).match(/\b(A\d)\s+miss/g) || []).forEach((m) => out.push(m.slice(0, 2)));
    }
    Object.entries(card.gates || {}).forEach(([k, v]) => { if (/^G\d$/.test(k) && String(v).toLowerCase() !== "pass") out.push(k); });
    return uniq(out).sort();
  }

  function build() {
    const CATd = G("CAT") || { papers: [] };
    const claims = new Map(((G("CLAIMS") || {}).claims || []).map((c) => [c.id, c]));
    const pillars = new Map((CATd.pillars || []).map((p) => [p.id, p]));
    X.runs = (CATd.runs || []).map((r) => ({
      id: r.id, date: day(r.startedAt), kind: r.kind || "", pr: prNum(r.pr), prUrl: r.pr || "",
      branch: r.branch || "", ids: new Set(r.paperIds || []), n: (r.paperIds || []).length,
    })).sort((a, b) => b.date.localeCompare(a.date) || b.id.localeCompare(a.id));
    X.latest = X.runs.find((r) => r.n > 0) || null;
    X.anchor = X.latest ? X.latest.date : day(CATd.generatedAt);
    const cards = new Map();
    ((G("REVIEWS") || {}).cards || []).forEach((c) => {
      if (!c.paperId) return;
      (cards.get(c.paperId) || cards.set(c.paperId, []).get(c.paperId)).push(c);
    });
    cards.forEach((list) => list.sort((a, b) => String(b.date).localeCompare(String(a.date))));
    X.rows = (CATd.papers || []).map((p) => {
      const runs = X.runs.filter((r) => r.ids.has(p.id) || (p.arxiv && r.ids.has(p.arxiv)) || (p.runIds || []).includes(r.id));
      const pc = cards.get(p.id) || (p.arxiv && cards.get(p.arxiv)) || [];
      const card = pc[0] || null;
      const claimIds = p.claimIds || [];
      const line = uniq(claimIds.map((id) => (String(id).startsWith("S-") ? "DBE-S" : String(id).startsWith("E-") ? "DBE" : "other")));
      const misses = parseMisses(card);
      const d = {
        p, card, runs,
        text: [p.title, (Array.isArray(p.authors) ? p.authors.join(" ") : p.authors), p.coreIdea, p.whyItMatters, p.limitation,
          p.arxiv, p.doi, p.venue, (p.tags || []).join(" "), claimIds.join(" "), card && card.plain && card.plain.core].join(" ").toLowerCase(),
        title: p.title || "",
        authors: Array.isArray(p.authors) ? p.authors.join(", ") : String(p.authors || ""),
        topic: p.fields || [],
        claim: claimIds,
        line: line.length ? line : ["none"],
        claimStatus: uniq(claimIds.map((id) => (claims.get(id) || {}).status).filter(Boolean)),
        decision: card ? card.action : (p.bindAction || "none"),
        bindAction: p.bindAction || "none",
        route: card ? card.route : "no card",
        role: p.role || "none",
        onPath: p.role !== "off-path",
        foundational: !!(p.foundational || p.role === "pillar" || p.role === "internal"),
        importance: p.importance, confidence: p.confidence, popularity: p.popularity,
        pubDate: day(p.date || (p.year ? p.year + "-01-01" : "")),
        year: p.year || (p.date ? +String(p.date).slice(0, 4) : null),
        runDate: runs.length ? runs[0].date : "",
        firstRunDate: runs.length ? runs[runs.length - 1].date : "",
        run: runs.map((r) => r.id),
        pr: uniq(runs.map((r) => r.pr).filter(Boolean)),
        cardDate: card ? day(card.date) : "",
        gateMiss: misses,
        gateMissCount: card ? misses.length : null,
        autoGatePass: card ? misses.length === 0 : false,
        hasCard: !!card,
        oa: p.oaStatus || "not recorded",
        sourceTier: p.sourceTier || "not recorded",
        venue: p.venue || "",
        source: p.source || "",
        pillar: p.pillarId || "none",
        suggestedPillar: !!p.suggestedPillar,
        pillarEffect: p.pillarEffect || "not recorded",
        tags: p.tags || [],
        lastSeen: [runs.length ? runs[0].date : "", card ? day(card.date) : ""].sort().pop() || "",
      };
      return d;
    });
    X.byId = new Map(X.rows.map((r) => [r.p.id, r]));
    const fieldLabel = (id) => ((CATd.fields || []).find((f) => f.id === id) || {}).short || id;
    const runLabel = (id) => { const r = X.runs.find((x) => x.id === id); return r ? r.date + (r.pr ? " · " + r.pr : "") + (r.kind && r.kind !== "daily" ? " · " + r.kind : "") : id; };
    const pillarLabel = (id) => (pillars.get(id) || {}).name || id;
    // type: multi | enum | num | date | text | bool
    X.fields = {
      text:          { label: "Any text", type: "text", group: false },
      title:         { label: "Title", type: "text", group: false },
      authors:       { label: "Authors", type: "text", group: false },
      topic:         { label: "Topic (field)", type: "multi", fmt: fieldLabel, order: (CATd.fields || []).map((f) => f.id) },
      claim:         { label: "Claim / lane (E-QEC, S-L3…)", type: "multi" },
      line:          { label: "Manuscript line (DBE / DBE-S)", type: "multi" },
      claimStatus:   { label: "Bound claim status", type: "multi" },
      decision:      { label: "Decision (latest card)", type: "enum", fmt: (v) => (v === "none" ? "unscored" : v) },
      bindAction:    { label: "Bind action (catalog)", type: "enum" },
      route:         { label: "Card route", type: "enum" },
      role:          { label: "Catalog role", type: "enum" },
      onPath:        { label: "On path (role ≠ off-path)", type: "bool" },
      foundational:  { label: "Foundational", type: "bool" },
      confidence:    { label: "Confidence", type: "num" },
      importance:    { label: "Importance", type: "num" },
      popularity:    { label: "Popularity", type: "num" },
      pubDate:       { label: "Published", type: "date" },
      year:          { label: "Year", type: "num", min: 1990, max: 2030 },
      runDate:       { label: "Run date (latest)", type: "date" },
      firstRunDate:  { label: "Run date (first)", type: "date" },
      run:           { label: "Observatory run", type: "multi", fmt: runLabel, order: X.runs.map((r) => r.id) },
      pr:            { label: "Run PR", type: "multi" },
      cardDate:      { label: "Review card date", type: "date" },
      gateMiss:      { label: "Gate misses (A1–A8, G1–G6)", type: "multi" },
      gateMissCount: { label: "Gate miss count", type: "num", min: 0, max: 14 },
      autoGatePass:  { label: "Auto-Gate A1–A8 pass", type: "bool" },
      hasCard:       { label: "Has review card", type: "bool" },
      oa:            { label: "Open-access status", type: "enum" },
      sourceTier:    { label: "Source tier", type: "enum" },
      pillar:        { label: "Pillar", type: "enum", fmt: pillarLabel },
      suggestedPillar: { label: "Suggests new pillar", type: "bool" },
      pillarEffect:  { label: "Pillar effect", type: "enum" },
      source:        { label: "Ingest source", type: "enum" },
      tags:          { label: "Tags", type: "multi" },
    };
    Object.entries(X.fields).forEach(([k, f]) => {
      f.key = k;
      if (f.type === "multi" || f.type === "enum") {
        const counts = new Map();
        X.rows.forEach((r) => [].concat(r[k]).forEach((v) => counts.set(v, (counts.get(v) || 0) + 1)));
        let vals = Array.from(counts.keys());
        if (f.order) vals.sort((a, b) => (f.order.indexOf(a) + 1 || 1e9) - (f.order.indexOf(b) + 1 || 1e9));
        else vals.sort((a, b) => counts.get(b) - counts.get(a) || String(a).localeCompare(String(b)));
        f.values = vals; f.counts = counts;
      }
      if (f.type === "num" && f.min == null) { f.min = 0; f.max = 100; }
    });
    X.built = true;
    latestIds = null;
  }

  /* ---------------- presets (scope) ---------------- */
  const PRESETS = [
    ["latest", "Latest run"],
    ["d30", "30 days"],
    ["d90", "90 days"],
    ["year", "Year"],
    ["all", "All"],
    ["foundational", "Foundational"],
  ];
  function inWindow(r, days) {
    const from = addDays(X.anchor, -days);
    return (r.lastSeen && r.lastSeen > from && r.lastSeen <= X.anchor)
      || (r.runs.some((x) => x.date > from && x.date <= X.anchor))
      || (r.pubDate > from && r.pubDate <= X.anchor);
  }
  function inLatest(r) {
    return !!X.latest && (X.latest.ids.has(r.p.id) || r.cardDate === X.latest.date);
  }
  function scopeTest(preset) {
    switch (preset) {
      case "latest": return inLatest;
      case "d30": return (r) => inWindow(r, 30);
      case "d90": return (r) => inWindow(r, 90);
      case "year": return (r) => inWindow(r, 365);
      case "foundational": return (r) => r.foundational;
      default: return () => true;
    }
  }
  function presetNote(preset) {
    if (preset === "latest" && X.latest) return "Run " + X.latest.date + (X.latest.pr ? " (" + X.latest.pr + ")" : "");
    const n = { d30: 30, d90: 90, year: 365 }[preset];
    if (n) return "Scored or published " + addDays(X.anchor, -n + 1) + " → " + X.anchor + " (latest run)";
    if (preset === "foundational") return "Pillar and program sources";
    return "Every catalog entry";
  }

  /* ---------------- state ---------------- */
  const OPS = {
    multi: [["any", "is any of"], ["none", "is none of"], ["all", "has all of"], ["empty", "is empty"]],
    enum: [["any", "is any of"], ["none", "is none of"]],
    num: [["between", "between"], ["gte", "≥"], ["lte", "≤"], ["missing", "is missing"]],
    date: [["between", "between"], ["after", "on or after"], ["before", "on or before"], ["last", "within last N days of latest run"], ["missing", "is empty"]],
    text: [["contains", "contains"], ["not", "does not contain"]],
    bool: [["is", "is"]],
  };
  const SORT_KEYS = ["lastSeen", "pubDate", "runDate", "cardDate", "confidence", "importance", "popularity", "gateMissCount", "title", "decision", "topic", "claim", "year"];
  const GROUP_KEYS = ["topic", "claim", "line", "decision", "claimStatus", "route", "role", "onPath", "run", "pr", "runDate", "pubDate", "cardDate", "confidence", "importance", "popularity", "gateMiss", "gateMissCount", "oa", "sourceTier", "pillar", "pillarEffect", "foundational", "autoGatePass", "year"];

  function defaults() {
    return {
      preset: "latest", q: "", slider: { k: "confidence", min: 0, max: 100 }, topics: [],
      tree: { op: "AND", items: [] }, group: [], sort: [{ k: "confidence", d: "desc" }],
      density: "detail", builder: false, limit: PAGE,
    };
  }
  let S = defaults();
  let VIEWS = [];
  let selectedView = "";

  function sanitize(s) {
    const d = defaults();
    if (!s || typeof s !== "object") return d;
    const out = Object.assign(d, s);
    if (!PRESETS.some(([id]) => id === out.preset)) out.preset = "all";
    if (!out.slider || typeof out.slider !== "object") out.slider = d.slider;
    if (!["confidence", "importance", "popularity"].includes(out.slider.k)) out.slider.k = "confidence";
    out.slider.min = Math.max(0, Math.min(100, +out.slider.min || 0));
    out.slider.max = Math.max(out.slider.min, Math.min(100, out.slider.max == null ? 100 : +out.slider.max));
    out.topics = Array.isArray(out.topics) ? out.topics.map(String) : [];
    out.group = Array.isArray(out.group) ? out.group.filter((k) => X.fields[k]).slice(0, 3) : [];
    out.sort = Array.isArray(out.sort) ? out.sort.filter((s2) => s2 && X.fields[s2.k] || s2 && s2.k === "lastSeen").slice(0, 4) : d.sort;
    if (!out.sort.length) out.sort = d.sort;
    out.tree = cleanTree(out.tree) || d.tree;
    out.q = String(out.q || "");
    out.limit = PAGE;
    return out;
  }
  function cleanTree(t, depth = 0) {
    if (!t || typeof t !== "object" || !Array.isArray(t.items)) return null;
    return {
      op: t.op === "OR" ? "OR" : "AND",
      items: t.items.map((it) => (it && Array.isArray(it.items) ? (depth < 2 ? cleanTree(it, depth + 1) : null)
        : it && X.fields[it.f] ? { f: it.f, o: String(it.o || ""), v: it.v } : null)).filter(Boolean),
    };
  }
  function persistable() { const c = JSON.parse(JSON.stringify(S)); delete c.limit; return c; }
  function save() {
    try { localStorage.setItem(STATE_KEY, JSON.stringify(persistable())); } catch (e) { /* private mode */ }
  }
  function loadState() {
    try { VIEWS = JSON.parse(localStorage.getItem(VIEWS_KEY) || "[]"); if (!Array.isArray(VIEWS)) VIEWS = []; } catch (e) { VIEWS = []; }
    const hs = readHashState();
    if (hs) { S = sanitize(hs); save(); return; }
    try { S = sanitize(JSON.parse(localStorage.getItem(STATE_KEY) || "null")); } catch (e) { S = defaults(); }
  }
  function b64e(str) { return btoa(unescape(encodeURIComponent(str))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }
  function b64d(str) { str = str.replace(/-/g, "+").replace(/_/g, "/"); while (str.length % 4) str += "="; return decodeURIComponent(escape(atob(str))); }
  function readHashState() {
    const m = location.hash.match(/[?&]v=([A-Za-z0-9_-]+)/);
    if (!m) return null;
    try { return JSON.parse(b64d(m[1])); } catch (e) { return null; }
  }
  function shareUrl() { return location.href.split("#")[0] + "#papers?v=" + b64e(JSON.stringify(persistable())); }

  /* ---------------- evaluation ---------------- */
  function asArr(v) { return v == null || v === "" ? [] : [].concat(v); }
  function evalCond(r, c) {
    const f = X.fields[c.f]; if (!f) return true;
    const val = r[c.f];
    const v = c.v;
    switch (f.type) {
      case "multi": case "enum": {
        const have = asArr(val).map(String); const want = asArr(v).map(String);
        if (c.o === "empty") return have.length === 0 || (have.length === 1 && /^(none|not recorded|no card)$/.test(have[0]));
        if (!want.length) return true;
        if (c.o === "none") return !want.some((w) => have.includes(w));
        if (c.o === "all") return want.every((w) => have.includes(w));
        return want.some((w) => have.includes(w));
      }
      case "num": {
        const n = val == null || val === "" ? null : +val;
        if (c.o === "missing") return n == null;
        if (n == null || !Number.isFinite(n)) return false;
        const a = Array.isArray(v) ? v : [v, v];
        if (c.o === "gte") return n >= +a[0];
        if (c.o === "lte") return n <= +(Array.isArray(v) ? a[1] : a[0]);
        return n >= +a[0] && n <= +a[1];
      }
      case "date": {
        const d = String(val || "");
        if (c.o === "missing") return !d;
        if (!d) return false;
        if (c.o === "last") { const n = Math.max(0, +v || 0); return d > addDays(X.anchor, -n) && d <= X.anchor; }
        const a = Array.isArray(v) ? v : [v, v];
        if (c.o === "after") return !a[0] || d >= a[0];
        if (c.o === "before") return !(Array.isArray(v) ? a[1] : a[0]) || d <= (Array.isArray(v) ? a[1] : a[0]);
        return (!a[0] || d >= a[0]) && (!a[1] || d <= a[1]);
      }
      case "text": {
        const s = String(v || "").toLowerCase().trim();
        if (!s) return true;
        const hit = String(val || "").toLowerCase().includes(s);
        return c.o === "not" ? !hit : hit;
      }
      case "bool": return !!val === (v === true || v === "true");
    }
    return true;
  }
  function evalTree(r, t) {
    const items = (t.items || []).filter((it) => it.items ? it.items.length : true);
    if (!items.length) return true;
    const test = (it) => (it.items ? evalTree(r, it) : evalCond(r, it));
    return t.op === "OR" ? items.some(test) : items.every(test);
  }
  function quickTest(r) {
    if (S.q) {
      const terms = S.q.toLowerCase().split(/\s+/).filter(Boolean);
      if (!terms.every((t) => r.text.includes(t))) return false;
    }
    const sl = S.slider;
    if (sl.min > 0 || sl.max < 100) { const n = r[sl.k]; if (n == null || n < sl.min || n > sl.max) return false; }
    if (S.topics.length && !S.topics.some((t) => r.topic.includes(t))) return false;
    return true;
  }
  function result() {
    const scope = scopeTest(S.preset);
    const parked = new Set(((G("FREEZE") || {}).parkedPaperIds) || []);
    const rows = X.rows.filter((r) => scope(r) && quickTest(r) && evalTree(r, S.tree) && (S.preset === "all" || !parked.has(r.p.id)));
    const cmp = comparator(S.sort);
    rows.sort(cmp);
    return rows;
  }
  function sortVal(r, k) {
    const v = r[k];
    if (Array.isArray(v)) return v.length ? v.slice().sort()[0] : null;
    return v === "" ? null : v;
  }
  function comparator(keys) {
    return (a, b) => {
      for (const { k, d } of keys) {
        const x = sortVal(a, k), y = sortVal(b, k);
        if (x == null && y == null) continue;
        if (x == null) return 1;            // missing values last, either direction
        if (y == null) return -1;
        let c = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y));
        if (c) return d === "asc" ? c : -c;
      }
      return String(a.title).localeCompare(String(b.title));
    };
  }
  function groupKeyVals(r, k) {
    const f = X.fields[k]; const v = r[k];
    if (f.type === "num") {
      if (v == null || v === "") return ["—"];
      if (k === "gateMissCount" || k === "year") return [String(v)];
      const lo = Math.min(90, Math.floor(+v / 10) * 10);
      return [lo + "–" + (lo === 90 ? 100 : lo + 9)];
    }
    if (f.type === "date") return [v ? (k === "pubDate" ? String(v).slice(0, 7) : v) : "—"];
    if (f.type === "bool") return [v ? "yes" : "no"];
    const arr = asArr(v);
    return arr.length ? arr.map(String) : ["—"];
  }
  function groupLabel(k, v) {
    const f = X.fields[k];
    return f.fmt && v !== "—" ? f.fmt(v) : v;
  }
  function groupSortCmp(k) {
    const f = X.fields[k];
    if (f.order) return (a, b) => (f.order.indexOf(a) + 1 || 1e9) - (f.order.indexOf(b) + 1 || 1e9);
    if (f.type === "num" || f.type === "date") return (a, b) => (a === "—") - (b === "—") || String(b).localeCompare(String(a), undefined, { numeric: true });
    return null; // by size
  }
  function groupRows(rows, keys) {
    if (!keys.length) return null;
    const [k, ...rest] = keys;
    const m = new Map();
    rows.forEach((r) => groupKeyVals(r, k).forEach((v) => (m.get(v) || m.set(v, []).get(v)).push(r)));
    let entries = Array.from(m.entries());
    const cmp = groupSortCmp(k);
    entries.sort(cmp ? (a, b) => cmp(a[0], b[0]) : (a, b) => b[1].length - a[1].length || String(a[0]).localeCompare(String(b[0])));
    return entries.map(([v, list]) => ({ k, v, rows: list, sub: groupRows(list, rest) }));
  }

  /* ---------------- rendering ---------------- */
  function decisionCls(d) {
    d = String(d || "").toUpperCase();
    if (["INCLUDE", "KEEP", "STRENGTHEN"].includes(d)) return "ok";
    if (["REJECT", "CUT"].includes(d)) return "danger";
    if (["HOLD", "WATCH", "NEW PILLAR"].includes(d)) return "warn";
    return "";
  }
  function rowHtml(r) {
    const p = r.p;
    const fl = X.fields.topic.fmt;
    const pr = r.runs[0];
    const detail = S.density === "detail";
    const idea = (r.card && r.card.plain && r.card.plain.core) || p.coreIdea || "";
    return `<article class="prow" data-pid="${h(p.id)}">
      <div class="prow-main">
        <div class="prow-top">
          <span class="tag ${decisionCls(r.decision)}">${h(r.decision === "none" ? "unscored" : r.decision)}</span>
          ${r.claim.map((c) => `<span class="tag acc">${h(c)}</span>`).join("")}
          ${r.onPath ? "" : `<span class="tag">off-path</span>`}
          ${r.foundational ? `<span class="tag acc">foundational</span>` : ""}
          <span class="dim">${h(r.pubDate)}${pr ? ` · run ${h(pr.date)}${pr.pr ? " " + h(pr.pr) : ""}` : ""}</span>
        </div>
        <h3><button type="button" class="linkish" data-id="${h(p.id)}">${h(p.title)}</button></h3>
        <p class="dim small">${h(r.authors.split(",").slice(0, 3).join(", "))}${r.authors.split(",").length > 3 ? " et al." : ""} · ${h(p.venue || "")}${p.url && /^https?:/.test(p.url) ? ` · <a href="${h(p.url)}" target="_blank" rel="noreferrer">source ↗</a>` : ""}</p>
        ${detail ? `<p class="clamp">${h(idea)}</p>
        ${p.whyItMatters ? `<p class="dim small clamp"><b>Why</b> ${h(p.whyItMatters)}</p>` : ""}` : ""}
        <p class="topics">${r.topic.map((t) => `<span>${h(fl(t))}</span>`).join("")}${r.gateMiss.length && detail ? `<span class="miss" title="Gate misses on the latest review card">miss ${h(r.gateMiss.join(" "))}</span>` : ""}</p>
      </div>
      <div class="gauges" title="Harvest metadata only. Not C, T, D, or A.">
        ${["confidence", "importance", "popularity"].map((k) => `<div><span>${k.slice(0, 4)}</span><b>${r[k] ?? "—"}</b><i style="--w:${Math.max(0, Math.min(100, r[k] || 0))}%"></i></div>`).join("")}
      </div>
    </article>`;
  }
  function renderList(rows) {
    if (!rows.length) return `<p class="empty">No papers match. Try <b>All</b> or remove a condition.</p>`;
    if (!S.group.length) {
      const shown = rows.slice(0, S.limit);
      return `<div class="plist">${shown.map(rowHtml).join("")}</div>` + (rows.length > shown.length
        ? `<button class="btn more" type="button" data-more="1">Show ${Math.min(PAGE, rows.length - shown.length)} more · ${shown.length} of ${rows.length}</button>` : "");
    }
    const tree = groupRows(rows, S.group);
    const paint = (groups, depth, path) => groups.map((g) => {
      const id = path + "/" + g.v;
      const lim = OPEN_LIMITS[id] || GROUP_PAGE;
      const body = g.sub ? paint(g.sub, depth + 1, id)
        : `<div class="plist">${g.rows.slice(0, lim).map(rowHtml).join("")}</div>` + (g.rows.length > lim ? `<button class="btn more" type="button" data-gmore="${h(id)}">Show more · ${lim} of ${g.rows.length}</button>` : "");
      return `<details class="grp d${depth}" ${CLOSED.has(id) ? "" : "open"} data-gid="${h(id)}"><summary><span class="gk">${h(X.fields[g.k].label)}</span> ${h(groupLabel(g.k, g.v))} <span class="count">${g.rows.length}</span></summary>${body}</details>`;
    }).join("");
    return paint(tree, 0, "");
  }
  const OPEN_LIMITS = {};
  const CLOSED = new Set();

  function fieldOptions(sel, filterFn) {
    return Object.values(X.fields).filter(filterFn || (() => true))
      .map((f) => `<option value="${f.key}" ${f.key === sel ? "selected" : ""}>${h(f.label)}</option>`).join("");
  }
  function defaultCond(fk) {
    const f = X.fields[fk];
    switch (f.type) {
      case "multi": case "enum": return { f: fk, o: "any", v: [] };
      case "num": return { f: fk, o: "between", v: [f.min, f.max] };
      case "date": return { f: fk, o: "last", v: 30 };
      case "bool": return { f: fk, o: "is", v: true };
      default: return { f: fk, o: "contains", v: "" };
    }
  }
  function dual(path, min, max, lo, hi, step) {
    return `<div class="dual" data-dual="${h(path)}" style="--lo:${(lo - min) / (max - min) * 100}%;--hi:${(hi - min) / (max - min) * 100}%">
      <input type="range" min="${min}" max="${max}" step="${step || 1}" value="${lo}" data-end="0" aria-label="minimum"/>
      <input type="range" min="${min}" max="${max}" step="${step || 1}" value="${hi}" data-end="1" aria-label="maximum"/>
      <output>${lo}–${hi}</output></div>`;
  }
  function valueEditor(c, path) {
    const f = X.fields[c.f];
    if (f.type === "multi" || f.type === "enum") {
      if (c.o === "empty") return "";
      const sel = asArr(c.v).map(String);
      const summary = sel.length ? sel.slice(0, 3).map((v) => f.fmt ? f.fmt(v) : v).join(", ") + (sel.length > 3 ? " +" + (sel.length - 3) : "") : "choose…";
      return `<details class="pick" data-pick="${h(path)}"><summary>${h(summary)}</summary><div class="pick-list">
        ${f.values.length > 12 ? `<input type="search" class="pick-q" placeholder="Filter values"/>` : ""}
        ${f.values.map((v) => `<label data-pv="${h(String(v).toLowerCase())} ${h(String(f.fmt ? f.fmt(v) : v).toLowerCase())}"><input type="checkbox" value="${h(v)}" ${sel.includes(String(v)) ? "checked" : ""}/> ${h(f.fmt ? f.fmt(v) : v)} <span class="dim">${f.counts.get(v)}</span></label>`).join("")}
      </div></details>`;
    }
    if (f.type === "num") {
      if (c.o === "missing") return "";
      const a = Array.isArray(c.v) ? c.v : [c.v, c.v];
      if (c.o === "between") return dual(path, f.min, f.max, +a[0], +a[1]);
      const one = c.o === "lte" ? (a[1] ?? a[0]) : a[0];
      return `<input type="number" class="val" data-val="${h(path)}" min="${f.min}" max="${f.max}" value="${h(one)}"/>`;
    }
    if (f.type === "date") {
      if (c.o === "missing") return "";
      if (c.o === "last") return `<input type="number" class="val" data-val="${h(path)}" min="0" value="${h(c.v)}"/> <span class="dim">days</span>`;
      const a = Array.isArray(c.v) ? c.v : [c.v, c.v];
      if (c.o === "between") return `<input type="date" class="val" data-val="${h(path)}" data-i="0" value="${h(a[0] || "")}"/><span class="dim">→</span><input type="date" class="val" data-val="${h(path)}" data-i="1" value="${h(a[1] || "")}"/>`;
      return `<input type="date" class="val" data-val="${h(path)}" value="${h(c.o === "before" ? (a[1] || a[0] || "") : (a[0] || ""))}"/>`;
    }
    if (f.type === "bool") return `<select class="val" data-val="${h(path)}"><option value="true" ${c.v === true || c.v === "true" ? "selected" : ""}>yes</option><option value="false" ${c.v === false || c.v === "false" ? "selected" : ""}>no</option></select>`;
    return `<input type="text" class="val" data-val="${h(path)}" value="${h(c.v || "")}" placeholder="text"/>`;
  }
  function condHtml(c, path) {
    const f = X.fields[c.f];
    return `<div class="cond" data-path="${h(path)}">
      <select data-cf="${h(path)}" aria-label="field">${fieldOptions(c.f)}</select>
      <select data-co="${h(path)}" aria-label="operator">${OPS[f.type].map(([o, l]) => `<option value="${o}" ${o === c.o ? "selected" : ""}>${h(l)}</option>`).join("")}</select>
      <span class="cv">${valueEditor(c, path)}</span>
      <button type="button" class="x" data-del="${h(path)}" aria-label="remove condition">×</button>
    </div>`;
  }
  function groupHtml(t, path, depth) {
    const items = t.items.map((it, i) => {
      const p2 = path === "" ? String(i) : path + "." + i;
      const joiner = i ? `<div class="joiner">${t.op}</div>` : "";
      return joiner + (it.items ? groupHtml(it, p2, depth + 1) : condHtml(it, p2));
    }).join("");
    return `<div class="cgroup ${depth ? "nested" : "root"}" data-gpath="${h(path)}">
      <div class="cg-head"><span class="dim">${depth ? "Group: match" : "Match"}</span>
        <span class="seg"><button type="button" data-op="${h(path)}" data-v="AND" class="${t.op === "AND" ? "on" : ""}">ALL (AND)</button><button type="button" data-op="${h(path)}" data-v="OR" class="${t.op === "OR" ? "on" : ""}">ANY (OR)</button></span>
        ${depth ? `<button type="button" class="x" data-del="${h(path)}" aria-label="remove group">×</button>` : ""}</div>
      ${items || `<p class="dim small">No conditions yet.</p>`}
      <div class="cg-add"><button type="button" class="ghost" data-addc="${h(path)}">+ Condition</button>${depth < 2 ? `<button type="button" class="ghost" data-addg="${h(path)}">+ Group</button>` : ""}</div>
    </div>`;
  }
  function nodeAt(path) {
    if (path === "" || path == null) return S.tree;
    return String(path).split(".").reduce((n, i) => n.items[+i], S.tree);
  }
  function parentOf(path) {
    const parts = String(path).split(".");
    const i = +parts.pop();
    return [parts.length ? nodeAt(parts.join(".")) : S.tree, i];
  }
  function countConds(t) { return t.items.reduce((n, it) => n + (it.items ? countConds(it) : 1), 0); }

  function toolsHtml() {
    const topicF = X.fields.topic;
    const sl = S.slider;
    const views = VIEWS.map((v, i) => `<option value="${i}" ${String(i) === selectedView ? "selected" : ""}>${h(v.name)}</option>`).join("");
    return `<div class="xbar">
      <div class="xrow presets" role="group" aria-label="Scope">
        ${PRESETS.map(([id, l]) => `<button type="button" class="chip ${S.preset === id ? "active" : ""}" data-preset="${id}">${l}</button>`).join("")}
        <span class="dim small" id="xscope">${h(presetNote(S.preset))}</span>
      </div>
      <div class="xrow">
        <input id="xq" type="search" placeholder="Search title, author, idea, arXiv, claim…" value="${h(S.q)}" aria-label="Search"/>
        <div class="sl">
          <select id="xslk" aria-label="Slider metric">${["confidence", "importance", "popularity"].map((k) => `<option value="${k}" ${sl.k === k ? "selected" : ""}>${k[0].toUpperCase() + k.slice(1)}</option>`).join("")}</select>
          ${dual("slider", 0, 100, sl.min, sl.max)}
        </div>
      </div>
      <div class="xrow topics-bar" role="group" aria-label="Topics">
        <button type="button" class="chip ${S.topics.length ? "" : "active"}" data-topic="">All topics <span>${X.rows.length}</span></button>
        ${topicF.values.map((t) => `<button type="button" class="chip ${S.topics.includes(t) ? "active" : ""}" data-topic="${h(t)}">${h(topicF.fmt(t))} <span>${topicF.counts.get(t)}</span></button>`).join("")}
      </div>
      <div class="xrow ctl">
        <button type="button" class="btn ${S.builder ? "on" : ""}" id="xbuild" aria-expanded="${S.builder}">Filters${countConds(S.tree) ? " · " + countConds(S.tree) : ""}</button>
        <label class="lab">Group <span id="xgroups">${S.group.map((k, i) => `<span class="pill">${h(X.fields[k].label)}<button type="button" data-ungroup="${i}" aria-label="remove grouping">×</button></span>`).join("")}</span>
          ${S.group.length < 3 ? `<select id="xgadd" aria-label="Add grouping"><option value="">+ group by…</option>${GROUP_KEYS.filter((k) => !S.group.includes(k)).map((k) => `<option value="${k}">${h(X.fields[k].label)}</option>`).join("")}</select>` : ""}</label>
        <label class="lab">Sort <span id="xsorts">${S.sort.map((s, i) => `<span class="pill"><select data-sk="${i}" aria-label="sort key">${SORT_KEYS.map((k) => `<option value="${k}" ${k === s.k ? "selected" : ""}>${h(k === "lastSeen" ? "Last scored/seen" : X.fields[k].label)}</option>`).join("")}</select><button type="button" data-sd="${i}" title="toggle direction">${s.d === "asc" ? "↑" : "↓"}</button>${S.sort.length > 1 ? `<button type="button" data-unsort="${i}" aria-label="remove sort">×</button>` : ""}</span>`).join("")}</span>
          ${S.sort.length < 4 ? `<button type="button" class="ghost" id="xsadd">+ then by</button>` : ""}</label>
        <span class="spacer"></span>
        <span class="seg"><button type="button" data-density="detail" class="${S.density === "detail" ? "on" : ""}">Detailed</button><button type="button" data-density="compact" class="${S.density === "compact" ? "on" : ""}">Compact</button></span>
      </div>
      ${S.builder ? `<div class="builder" id="xbuilder">${groupHtml(S.tree, "", 0)}</div>` : ""}
      <div class="xrow views">
        <select id="xview" aria-label="Saved views"><option value="">Saved views${VIEWS.length ? " (" + VIEWS.length + ")" : ""}…</option>${views}</select>
        <button type="button" class="ghost" id="xsave">Save view</button>
        ${VIEWS.length ? `<button type="button" class="ghost" id="xdelview">Delete view</button>` : ""}
        <button type="button" class="ghost" id="xshare">Copy link</button>
        <button type="button" class="ghost" id="xreset">Reset</button>
        <span class="spacer"></span>
        <span class="dim small" id="xcount"></span>
      </div>
    </div>`;
  }

  function latestBrief() {
    if (S.preset !== "latest" || !X.latest || S.group.length) return "";
    const r = X.latest;
    const rows = X.rows.filter(inLatest);
    const by = (d) => rows.filter((x) => x.decision === d).length;
    return `<p class="brief"><b>Latest drop · ${h(r.date)}</b>${r.pr ? ` · <a href="${h(r.prUrl)}" target="_blank" rel="noreferrer">${h(r.pr)}</a>` : ""} · ${rows.length} scored · ${by("HOLD")} hold · ${by("REJECT")} reject${by("INCLUDE") ? " · " + by("INCLUDE") + " include" : ""}</p>`;
  }

  function paintResults() {
    const rows = result();
    const out = document.getElementById("xresults");
    if (!out) return;
    out.innerHTML = latestBrief() + renderList(rows);
    const cnt = document.getElementById("xcount");
    if (cnt) cnt.textContent = rows.length + " of " + X.rows.length + " papers";
    const sc = document.getElementById("xscope");
    if (sc) sc.textContent = presetNote(S.preset);
    const fb = document.getElementById("xbuild");
    if (fb) fb.textContent = "Filters" + (countConds(S.tree) ? " · " + countConds(S.tree) : "");
    save();
  }
  function paintAll() {
    const tools = document.getElementById("tools");
    const main = document.getElementById("main");
    tools.innerHTML = toolsHtml();
    main.innerHTML = `<div id="xresults"></div>`;
    wireTools();
    paintResults();
  }

  /* ---------------- events ---------------- */
  function readPickValues(det) { return Array.from(det.querySelectorAll("input[type=checkbox]:checked")).map((i) => i.value); }
  function onDual(el, done) {
    const [a, b] = el.querySelectorAll("input[type=range]");
    const upd = (commit) => {
      let lo = +a.value, hi = +b.value;
      if (lo > hi) { if (document.activeElement === a) { lo = hi; a.value = lo; } else { hi = lo; b.value = hi; } }
      const min = +a.min, max = +a.max;
      el.style.setProperty("--lo", (lo - min) / (max - min) * 100 + "%");
      el.style.setProperty("--hi", (hi - min) / (max - min) * 100 + "%");
      el.querySelector("output").textContent = lo + "–" + hi;
      done(lo, hi, commit);
    };
    a.addEventListener("input", () => upd(false)); b.addEventListener("input", () => upd(false));
    a.addEventListener("change", () => upd(true)); b.addEventListener("change", () => upd(true));
  }
  let tmr = null;
  const later = (fn) => { clearTimeout(tmr); tmr = setTimeout(fn, 120); };

  function wireTools() {
    const tools = document.getElementById("tools");
    tools.querySelectorAll("[data-preset]").forEach((b) => b.onclick = () => { S.preset = b.dataset.preset; S.limit = PAGE; tools.querySelectorAll("[data-preset]").forEach((x) => x.classList.toggle("active", x === b)); paintResults(); });
    const q = document.getElementById("xq");
    q.oninput = () => later(() => { S.q = q.value; S.limit = PAGE; paintResults(); });
    document.getElementById("xslk").onchange = (e) => { S.slider.k = e.target.value; paintResults(); };
    onDual(tools.querySelector('[data-dual="slider"]'), (lo, hi) => { S.slider.min = lo; S.slider.max = hi; S.limit = PAGE; later(paintResults); });
    tools.querySelectorAll("[data-topic]").forEach((b) => b.onclick = () => {
      const t = b.dataset.topic;
      if (!t) S.topics = [];
      else S.topics = S.topics.includes(t) ? S.topics.filter((x) => x !== t) : S.topics.concat(t);
      tools.querySelectorAll("[data-topic]").forEach((x) => x.classList.toggle("active", x.dataset.topic ? S.topics.includes(x.dataset.topic) : !S.topics.length));
      S.limit = PAGE; paintResults();
    });
    document.getElementById("xbuild").onclick = () => { S.builder = !S.builder; if (S.builder && !S.tree.items.length) S.tree.items.push(defaultCond("decision")); paintAll(); };
    const gadd = document.getElementById("xgadd");
    if (gadd) gadd.onchange = () => { if (gadd.value) { S.group.push(gadd.value); paintAll(); } };
    tools.querySelectorAll("[data-ungroup]").forEach((b) => b.onclick = () => { S.group.splice(+b.dataset.ungroup, 1); paintAll(); });
    tools.querySelectorAll("[data-sk]").forEach((s) => s.onchange = () => { S.sort[+s.dataset.sk].k = s.value; paintResults(); });
    tools.querySelectorAll("[data-sd]").forEach((b) => b.onclick = () => { const s = S.sort[+b.dataset.sd]; s.d = s.d === "asc" ? "desc" : "asc"; b.textContent = s.d === "asc" ? "↑" : "↓"; paintResults(); });
    tools.querySelectorAll("[data-unsort]").forEach((b) => b.onclick = () => { S.sort.splice(+b.dataset.unsort, 1); paintAll(); });
    const sadd = document.getElementById("xsadd");
    if (sadd) sadd.onclick = () => { S.sort.push({ k: SORT_KEYS.find((k) => !S.sort.some((s) => s.k === k)) || "title", d: "desc" }); paintAll(); };
    tools.querySelectorAll("[data-density]").forEach((b) => b.onclick = () => { S.density = b.dataset.density; tools.querySelectorAll("[data-density]").forEach((x) => x.classList.toggle("on", x === b)); paintResults(); });
    // saved views
    const vsel = document.getElementById("xview");
    vsel.onchange = () => { selectedView = vsel.value; const v = VIEWS[+vsel.value]; if (v) { S = sanitize(JSON.parse(JSON.stringify(v.state))); paintAll(); toastX("Loaded view “" + v.name + "”"); } };
    document.getElementById("xsave").onclick = () => {
      const name = (prompt("Name this view", "My view " + (VIEWS.length + 1)) || "").trim();
      if (!name) return;
      VIEWS = VIEWS.filter((v) => v.name !== name).concat({ name, state: persistable() });
      selectedView = String(VIEWS.length - 1);
      try { localStorage.setItem(VIEWS_KEY, JSON.stringify(VIEWS)); } catch (e) { /* ignore */ }
      paintAll(); toastX("Saved view “" + name + "” in this browser");
    };
    const dv = document.getElementById("xdelview");
    if (dv) dv.onclick = () => {
      const i = +vsel.value;
      if (!(i >= 0) || !VIEWS[i] || vsel.value === "") { toastX("Pick a saved view first"); return; }
      const name = VIEWS[i].name; VIEWS.splice(i, 1); selectedView = "";
      try { localStorage.setItem(VIEWS_KEY, JSON.stringify(VIEWS)); } catch (e) { /* ignore */ }
      paintAll(); toastX("Deleted “" + name + "”");
    };
    document.getElementById("xshare").onclick = () => {
      const url = shareUrl();
      history.replaceState(null, "", url);
      (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(() => toastX("Link to this view copied"), () => toastX("Link is in the address bar"));
    };
    document.getElementById("xreset").onclick = () => {
      S = defaults();
      try { localStorage.removeItem(STATE_KEY); } catch (e) { /* ignore */ }
      Object.keys(OPEN_LIMITS).forEach((k) => delete OPEN_LIMITS[k]); CLOSED.clear();
      history.replaceState(null, "", location.href.split("#")[0] + "#papers");
      paintAll(); toastX("Filters reset. Saved views kept.");
    };
    const b = document.getElementById("xbuilder");
    if (b) wireBuilder(b);
  }
  function wireBuilder(b) {
    b.querySelectorAll("[data-op]").forEach((x) => x.onclick = () => { nodeAt(x.dataset.op).op = x.dataset.v; paintAll(); });
    b.querySelectorAll("[data-addc]").forEach((x) => x.onclick = () => { nodeAt(x.dataset.addc).items.push(defaultCond("topic")); paintAll(); });
    b.querySelectorAll("[data-addg]").forEach((x) => x.onclick = () => { nodeAt(x.dataset.addg).items.push({ op: "OR", items: [defaultCond("topic")] }); paintAll(); });
    b.querySelectorAll("[data-del]").forEach((x) => x.onclick = () => { const [par, i] = parentOf(x.dataset.del); par.items.splice(i, 1); paintAll(); });
    b.querySelectorAll("[data-cf]").forEach((x) => x.onchange = () => { const [par, i] = parentOf(x.dataset.cf); par.items[i] = defaultCond(x.value); paintAll(); });
    b.querySelectorAll("[data-co]").forEach((x) => x.onchange = () => {
      const c = nodeAt(x.dataset.co); const f = X.fields[c.f]; c.o = x.value;
      if (f.type === "num" && !Array.isArray(c.v)) c.v = [f.min, f.max];
      if (f.type === "date") c.v = c.o === "last" ? 30 : (Array.isArray(c.v) ? c.v : ["", ""]);
      paintAll();
    });
    b.querySelectorAll("[data-pick]").forEach((det) => {
      const c = nodeAt(det.dataset.pick);
      det.addEventListener("change", (e) => { if (e.target.type === "checkbox") { c.v = readPickValues(det); const sum = det.querySelector("summary"); const f = X.fields[c.f]; sum.textContent = c.v.length ? c.v.slice(0, 3).map((v) => f.fmt ? f.fmt(v) : v).join(", ") + (c.v.length > 3 ? " +" + (c.v.length - 3) : "") : "choose…"; paintResults(); } });
      const pq = det.querySelector(".pick-q");
      if (pq) pq.addEventListener("input", () => { const s = pq.value.toLowerCase(); det.querySelectorAll("label[data-pv]").forEach((l) => l.hidden = s && !l.dataset.pv.includes(s)); });
    });
    b.querySelectorAll("[data-dual]").forEach((el) => { const c = nodeAt(el.dataset.dual); onDual(el, (lo, hi) => { c.v = [lo, hi]; later(paintResults); }); });
    b.querySelectorAll("[data-val]").forEach((x) => x.addEventListener(x.tagName === "SELECT" ? "change" : "input", () => {
      const c = nodeAt(x.dataset.val); const f = X.fields[c.f];
      if (f.type === "bool") c.v = x.value === "true";
      else if (f.type === "text") c.v = x.value;
      else if (f.type === "num") { const n = +x.value; c.v = c.o === "lte" ? [f.min, n] : [n, f.max]; }
      else if (f.type === "date") {
        if (c.o === "last") c.v = +x.value || 0;
        else if (c.o === "between") { const a = Array.isArray(c.v) ? c.v.slice() : ["", ""]; a[+x.dataset.i] = x.value; c.v = a; }
        else c.v = c.o === "before" ? ["", x.value] : [x.value, ""];
      }
      later(paintResults);
    }));
  }
  function wireResults() {
    const main = document.getElementById("main");
    main.addEventListener("click", (e) => {
      if (G("tab") !== "papers") return;
      const more = e.target.closest("[data-more]");
      if (more) { S.limit += PAGE; paintResults(); return; }
      const gm = e.target.closest("[data-gmore]");
      if (gm) { OPEN_LIMITS[gm.dataset.gmore] = (OPEN_LIMITS[gm.dataset.gmore] || GROUP_PAGE) + 60; paintResults(); return; }
    });
    main.addEventListener("toggle", (e) => {
      const d = e.target; if (!d.matches || !d.matches("details.grp")) return;
      if (d.open) CLOSED.delete(d.dataset.gid); else CLOSED.add(d.dataset.gid);
    }, true);
  }
  function toastX(msg) { if (typeof window.toast === "function") window.toast(msg); }

  /* ---------------- detail block for the paper overlay ---------------- */
  function detail(id) {
    if (!X.built) build();
    const r = X.byId.get(id); if (!r) return "";
    const c = r.card;
    return `<dl class="facts">
      <div><dt>Decision</dt><dd><span class="tag ${decisionCls(r.decision)}">${h(r.decision)}</span>${c ? ` <span class="dim small">${h(c.route)} · card ${h(r.cardDate)}</span>` : ""}</dd></div>
      <div><dt>Runs</dt><dd>${r.runs.length ? r.runs.map((x) => x.prUrl ? `<a href="${h(x.prUrl)}" target="_blank" rel="noreferrer">${h(x.date)} ${h(x.pr)}</a>` : h(x.date)).join(" · ") : "—"}</dd></div>
      <div><dt>Gate misses</dt><dd class="mono">${c ? (r.gateMiss.join(" ") || "none") : "—"}</dd></div>
      <div><dt>Open access</dt><dd>${h(r.oa)}${r.p.fulltextUrl ? ` · <a href="${h(r.p.fulltextUrl)}" target="_blank" rel="noreferrer">full text ↗</a>` : ""}</dd></div>
      ${c && c.score ? `<div><dt>Score</dt><dd class="mono">${h(c.score)}</dd></div>` : ""}
    </dl>`;
  }

  /* ---------------- public API used by lab.js ---------------- */
  let wired = false, stateLoaded = false, latestIds = null;
  window.Explorer = {
    connect(fn) { CTX = fn; },
    build,
    render() {
      if (!X.built) build();
      if (!stateLoaded) { loadState(); stateLoaded = true; }
      if (!wired) { wireResults(); wired = true; }
      paintAll();
    },
    detail,
    latestRun() { if (!X.built) build(); return X.latest; },
    latestPaperIds() { if (!X.built) build(); return latestIds || (latestIds = new Set(X.rows.filter(inLatest).map((r) => r.p.id))); },
    inWindow(id, days) { if (!X.built) build(); const r = X.byId.get(id); return !!r && inWindow(r, days); },
    _x: X, _state: () => S,
  };
})();
