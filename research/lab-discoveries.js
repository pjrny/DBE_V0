// Q=1000 discoveries: renders research/discoveries/discoveries.json inside the Engine tab
// (DBE and DBE-S panels, Significant candidates, Failures log) and a count on the Q ledger tab.
// Read-only view. Loaded before lab.js; lab.js calls Disc.load() and the html helpers.
const Disc = (() => {
  const OI_URL = "https://github.com/pjrny/DBE_V0/blob/feature/research-grade-physics/research/OPEN_ISSUES.md";
  const KINDS = [
    ["all", "All"],
    ["discovery", "Discoveries"],
    ["test", "Tests"],
    ["failure", "Failures"],
    ["significant-candidate", "Candidates"],
  ];
  const KIND_LABEL = { discovery: "discovery", test: "test", failure: "failure", "significant-candidate": "significant candidate" };
  let data = { updated: "", entries: [] };
  let oiTitles = {};
  let kind = "all";

  const esc = (s) => String(s ?? "")
    .replace(/&/g, "&" + "amp;").replace(/</g, "&" + "lt;").replace(/>/g, "&" + "gt;")
    .replace(/"/g, "&" + "quot;").replace(/'/g, "&#39;");
  const safeUrl = (u) => (/^https?:\/\//i.test(String(u)) ? String(u) : "");
  const tierCls = (t) => ({ PROVED: "ok", CONDITIONAL: "acc", OPEN: "warn", "SEMANTICALLY UNVERIFIED": "danger" }[t] || "");
  const statusCls = (s) => ({ accepted: "ok", killed: "danger", proposed: "warn" }[s] || "");
  const byNewest = (a, b) => String(b.date).localeCompare(String(a.date)) || String(b.id).localeCompare(String(a.id));

  function load(doc, issues) {
    const list = doc && Array.isArray(doc.entries) ? doc.entries.filter((e) => e && typeof e === "object") : [];
    data = { updated: (doc && doc.updated) || "", entries: list.slice().sort(byNewest) };
    oiTitles = {};
    ((issues && issues.issues) || []).forEach((i) => { oiTitles[i.id] = i.title; });
  }
  const forPaper = (key) => data.entries.filter((e) => e.paper === key || e.paper === "both");
  const ofKinds = (ks) => data.entries.filter((e) => ks.includes(e.kind));
  const shown = (list) => (kind === "all" ? list : list.filter((e) => e.kind === kind));

  function oiLink(id) {
    const t = oiTitles[id];
    return "<a class=\"tag acc\" href=\"" + OI_URL + "\" target=\"_blank\" rel=\"noreferrer\" title=\"" + esc(t ? id + " · " + t : id + " (see OPEN_ISSUES.md)") + "\">" + esc(id) + "</a>";
  }
  function testBlock(t) {
    if (!t) return "";
    const row = (k, v) => "<dt>" + k + "</dt><dd>" + (v ? esc(v) : "<span class=\"dim\">pending</span>") + "</dd>";
    return "<h4 class=\"dh\">Test</h4><dl class=\"facts dtest\">" + row("Hypothesis", t.hypothesis) + row("Null", t.null) + row("Kill criterion", t.kill) + row("Result", t.result) + "</dl>";
  }
  function entry(e, showPaper) {
    const src = (e.sources || []).map((s) => ({ title: s && s.title, url: safeUrl(s && s.url) }))
      .map((s) => s.url ? "<li><a href=\"" + esc(s.url) + "\" target=\"_blank\" rel=\"noreferrer\">" + esc(s.title || s.url) + "</a></li>" : "<li>" + esc(s.title || "") + " <span class=\"dim\">(no valid link)</span></li>").join("");
    const ois = (e.openIssues || []).map(oiLink).join("");
    const body = (e.detail ? "<h4 class=\"dh\">Detail</h4><p class=\"small\">" + esc(e.detail) + "</p>" : "")
      + testBlock(e.test)
      + (e.fastestPath ? "<h4 class=\"dh\">How it was found</h4><p class=\"small\">" + esc(e.fastestPath) + "</p>" : "")
      + (src ? "<h4 class=\"dh\">Sources</h4><ul class=\"small dsrc\">" + src + "</ul>" : "<p class=\"small dim\">No sources listed.</p>");
    return "<article class=\"card dentry\" data-did=\"" + esc(e.id) + "\"><div class=\"dtop\">"
      + "<span class=\"meta mono\">" + esc(e.date) + "</span> "
      + "<span class=\"tag\">" + esc(KIND_LABEL[e.kind] || e.kind) + "</span>"
      + "<span class=\"tag " + tierCls(e.evidence_tier) + "\">" + esc(e.evidence_tier) + "</span>"
      + "<span class=\"tag " + statusCls(e.status) + "\">" + esc(e.status) + "</span>"
      + (showPaper ? "<span class=\"tag acc\">" + esc(e.paper) + "</span>" : "")
      + (e.section ? "<span class=\"tag\">" + esc(e.section) + "</span>" : "")
      + "</div><h3>" + esc(e.title) + "</h3><p>" + esc(e.summary_plain) + "</p>"
      + (ois ? "<div>" + ois + "</div>" : "")
      + "<details class=\"dmore\"><summary>Detail, test, sources</summary>" + body + "</details></article>";
  }
  function list(items, showPaper, emptyText) {
    return items.length ? items.map((e) => entry(e, showPaper)).join("") : "<p class=\"empty dempty\">" + esc(emptyText) + "</p>";
  }
  function panel(key, label, version, id) {
    const all = forPaper(key);
    const items = shown(all);
    const empty = all.length ? "No " + (KIND_LABEL[kind] || kind) + " entries for " + label + " yet." : "No Q=1000 discoveries logged for " + label + " yet. The daily pass adds them here.";
    return "<section class=\"dpanel\" id=\"" + id + "\"><p class=\"kicker\">" + esc(version) + "</p><h3>" + esc(label) + " · Q=1000 discoveries <span class=\"count mono\">" + all.length + "</span></h3>"
      + list(items, all.some((e) => e.paper === "both"), empty) + "</section>";
  }
  function view(id, title, ks, emptyText) {
    const items = ofKinds(ks);
    return "<section class=\"dpanel\" id=\"" + id + "\"><h3>" + esc(title) + " <span class=\"count mono\">" + items.length + "</span></h3>" + list(items, true, emptyText) + "</section>";
  }
  function counts() {
    const c = { all: data.entries.length };
    KINDS.slice(1).forEach(([k]) => { c[k] = data.entries.filter((e) => e.kind === k).length; });
    return c;
  }
  function chips() {
    const c = counts();
    return "<div class=\"xrow dkinds\" role=\"group\" aria-label=\"Filter discoveries by kind\">" + KINDS.map(([k, l]) =>
      "<button type=\"button\" class=\"chip" + (k === kind ? " active" : "") + "\" data-dkind=\"" + k + "\">" + l + " <span>" + c[k] + "</span></button>").join("") + "</div>";
  }
  // Engine tab: panels under the DBE and DBE-S cards.
  function engineHtml(dbe, dbes) {
    return "<h2 id=\"discoveries\">Q=1000 discoveries</h2>"
      + "<p class=\"notice\">Output of the daily discovery pass, logged in <code>research/discoveries/discoveries.json</code>. Working proposals with the pass's own evidence tier: they do not change any claim, C level or paper text until the owner approves." + (data.updated ? " Log updated " + esc(data.updated) + "." : "") + "</p>"
      + chips()
      + "<div class=\"grid dgrid\">" + panel("DBE", "DBE", dbe, "disc-dbe") + panel("DBE-S", "DBE-S", dbes, "disc-dbes") + "</div>"
      + "<div class=\"grid dgrid\">"
      + view("disc-candidates", "Significant candidates (any field)", ["significant-candidate"], "No significant candidates yet. Anything that looks fundamentally significant goes here, even if it has nothing to do with Q=1000.")
      + view("disc-failures", "Failures log", ["failure"], "No failures logged yet. Dead ends, killed hypotheses and wrong sources are recorded here.")
      + "</div>";
  }
  // Q ledger tab: one compact card with counts and a jump link.
  function ledgerHtml() {
    const c = counts();
    const open = data.entries.filter((e) => e.status === "proposed").length;
    return "<article class=\"card\" id=\"disc-ledger\"><p class=\"kicker\">Daily discovery pass</p><h3>Q=1000 discoveries</h3><p class=\"meta\">"
      + (c.all ? c.all + " logged · " + c.discovery + " discoveries · " + c.test + " tests · " + c.failure + " failures · " + c["significant-candidate"] + " candidates · " + open + " still proposed"
        : "Nothing logged yet. The daily pass appends here once it has run.")
      + "</p><button type=\"button\" class=\"chip\" data-gotab=\"engine\" data-scroll=\"discoveries\">Open DBE / DBE-S panels</button></article>";
  }
  return {
    load, engineHtml, ledgerHtml,
    setKind: (k) => { kind = KINDS.some(([x]) => x === k) ? k : "all"; },
    _state: () => ({ kind, n: data.entries.length }),
  };
})();
