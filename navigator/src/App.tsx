import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import { claimsByConcept, inventory, runtime, sourceById } from "./data";
import { Atlas } from "./components/Atlas";
import { Filters } from "./components/Filters";
import { Header } from "./components/Header";
import { Inspector } from "./components/Inspector";
import { Queue } from "./components/Queue";
import { ScaleRun } from "./components/ScaleRun";
import { Icon } from "./icons";
import { useNavigatorState } from "./useNavigatorState";
import w23 from "../../docs/SDBES/data/V9_W23_CHECKED_DECISION.json";

const KnowledgeUniverse = lazy(() => import("./components/KnowledgeUniverse").then(m => ({ default: m.KnowledgeUniverse })));
const DiscoveryWorkbench = lazy(() => import("./components/DiscoveryWorkbench").then(m => ({ default: m.DiscoveryWorkbench })));

const w23ReceiptUrl = "data:application/json;charset=utf-8," + encodeURIComponent(JSON.stringify(w23, null, 2));

export function App() {
  const state = useNavigatorState();
  type Surface = "universe" | "records" | "discovery";
  const readSurface = (): Surface => {
    const params = new URLSearchParams(window.location.search);
    const value = params.get("surface");
    if (value === "records" || value === "discovery" || value === "universe") return value;
    return params.has("lens") ? "universe" : "records";
  };
  const [surface, setSurface] = useState<Surface>(readSurface);
  useEffect(() => {
    const sync = () => setSurface(readSurface());
    window.addEventListener("popstate", sync);
    return () => window.removeEventListener("popstate", sync);
  }, []);
  const changeSurface = (next: Surface) => {
    setSurface(next);
    const params = new URLSearchParams(window.location.search);
    params.set("surface", next);
    const query = params.toString();
    window.history.pushState(null, "", `${window.location.pathname}${query ? `?${query}` : ""}`);
  };
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [queueOpen, setQueueOpen] = useState(false);
  const concepts = useMemo(() => {
    const needle = state.query.trim().toLowerCase();
    return inventory.concepts.filter((concept) => {
      const relatedClaims = (claimsByConcept.get(concept.id) ?? []).flatMap((claim) => [claim.id, claim.title, claim.direct_claim, claim.application_claim]);
      const relatedSources = concept.source_refs.flatMap((id) => {
        const source = sourceById.get(id);
        return source ? [source.id, source.title] : [];
      });
      const queryMatch = !needle || [concept.id, concept.title, concept.domain, concept.bounded_question, ...concept.tags, ...relatedClaims, ...relatedSources].join(" ").toLowerCase().includes(needle);
      return queryMatch && (state.domain === "ALL" || concept.domain_code === state.domain) && (state.classCode === "ALL" || concept.discovery_class === state.classCode);
    });
  }, [state.query, state.domain, state.classCode]);
  const selected = inventory.concepts.find((concept) => concept.id === state.selectedId) ?? concepts[0] ?? inventory.concepts[0];
  const filterCount = Number(state.domain !== "ALL") + Number(state.classCode !== "ALL");

  const exportSession = () => {
    const session = {
      exported_at: new Date().toISOString(),
      mode: runtime.mode,
      filters: { query: state.query, domain: state.domain, discovery_class: state.classCode },
      selected_record: selected.id,
      tab: state.tab,
      surface,
      lens: new URLSearchParams(window.location.search).get("lens") ?? "universe",
      atlas_snapshots: inventory.source_snapshots ?? [],
      note: "Navigation state only; this export is not a scientific assessment.",
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(session, null, 2)], { type: "application/json" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `sdbes-session-${selected.id}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return <div className="app-shell">
    {surface === "discovery" ? <header className="v9-topbar"><div className="brand"><strong>SDBES</strong><span>Research navigator</span></div><span>Planning preview · evidence preserved</span></header> : <Header query={state.query} onQuery={state.setQuery} onExport={exportSession}/>}
    {surface !== "discovery" && <><div className="integrity-banner"><Icon name="warning"/><strong>Staging boundary:</strong><span>{inventory.warning}</span></div><ScaleRun /></>}
    <nav className="v8-switch" aria-label="Research navigation mode">
      <button aria-pressed={surface !== "discovery"} onClick={() => changeSurface("records")}>Read</button>
      <button aria-pressed={surface === "discovery"} onClick={() => changeSurface("discovery")}>Discovery</button>
      <span className="v8-switch-note">6 domains · 90 discovery concepts · evidence first</span>
    </nav>
    {surface !== "discovery" && <nav className="v8-switch read-views" aria-label="Read view">
      <button aria-pressed={surface === "records"} onClick={() => changeSurface("records")}>Evidence record table</button>
      <button aria-pressed={surface === "universe"} onClick={() => changeSurface("universe")}>Knowledge universe · V8</button>
      <a href="https://pjrny.github.io/DBE_V0/research/lab.html#papers" target="_blank" rel="noreferrer">Observatory paper explorer ↗</a>
    </nav>}
    {surface !== "universe" && <details className="checked-receipt">
      <summary>W23 · Checked circuit preparation</summary>
      <p>{w23.assessment.verified_claim} Retained for method development. Larger circuits and fault enumeration remain author-reported. Hardware applicability is open.</p>
      <p>Authentic Human lists W23 as {w23.admission.upstream_status}. This check uses arXiv v{w23.admission.primary_version}.</p>
      <a href={`${w23.admission.primary_url}#${w23.assessment.locators[0]}`}>Primary circuit listing</a>
      {" · "}<a href={w23ReceiptUrl} download="V9_W23_CHECKED_DECISION.json">Download checked decision</a>
    </details>}
    <details className="checked-receipt">
      <summary>Research intelligence — historical pilot (2026-12-20)</summary>
      <p>Historical reporting only; not live admission, new scientific results or automatic Flywheel execution.</p>
      <p><a href="https://github.com/pjrny/DBE_V0/blob/6bab80d1aaee7d8091df80f7433691c341ca8b21/docs/SDBES/research/intelligence/pilot-report.md">Daily intelligence and frontier</a>{" · "}<a href="https://github.com/pjrny/DBE_V0/blob/6bab80d1aaee7d8091df80f7433691c341ca8b21/docs/SDBES/research/intelligence/historical-report.json">Evidence and source feedback</a>{" · "}<a href="https://github.com/pjrny/DBE_V0/blob/6bab80d1aaee7d8091df80f7433691c341ca8b21/docs/SDBES/research/intelligence/visual-contract.json">Visual standards</a>{" · "}<a href="https://github.com/pjrny/DBE_V0/blob/6bab80d1aaee7d8091df80f7433691c341ca8b21/docs/SDBES/research/intelligence/flywheel-lead.json">Governed desk candidate</a></p>
    </details>
    {surface !== "discovery" && (state.query || filterCount > 0) && <div className="filter-caution"><Icon name="info"/><span>Current filters may hide relevant challenging or null records. Clear filters before interpreting the evidence set.</span><button onClick={() => { state.setQuery(""); state.setDomain("ALL"); state.setClassCode("ALL"); }}>Clear filters</button></div>}
    {surface === "discovery" ? <Suspense fallback={<p role="status">Loading discovery workbench…</p>}><DiscoveryWorkbench/></Suspense> : <><main className={`workspace ${surface === "universe" ? "v8-layout" : ""}`}>
      <div className={`filter-drawer ${filtersOpen ? "open" : ""}`}><Filters domain={state.domain} classCode={state.classCode} onDomain={state.setDomain} onClass={state.setClassCode} onClose={() => setFiltersOpen(false)}/></div>
      <Filters domain={state.domain} classCode={state.classCode} onDomain={state.setDomain} onClass={state.setClassCode}/>
      {surface === "universe" ?
        <Suspense fallback={<p role="status">Loading knowledge visualization…</p>}><KnowledgeUniverse concepts={concepts} selected={selected} onSelect={(id) => { state.setSelectedId(id); state.setTab("evidence"); }} onOpenFilters={() => setFiltersOpen(true)} filterCount={filterCount}/></Suspense> :
        <Atlas concepts={concepts} selectedId={selected.id} onSelect={(id) => { state.setSelectedId(id); state.setTab("evidence"); }} onOpenFilters={() => setFiltersOpen(true)} filterCount={filterCount}/> }
      <Inspector concept={selected} tab={state.tab} onTab={state.setTab}/>
    </main>
    <div className="desktop-queue"><Queue expanded={queueOpen} onToggle={() => setQueueOpen((value) => !value)}/></div>
    </>}
  </div>;
}
