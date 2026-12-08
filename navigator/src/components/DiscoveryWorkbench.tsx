import { useEffect, useMemo, useState } from "react";
import { evaluateGate, type ScenarioTruth } from "../v8Math";
import {
  affineControl, DEFAULT_POLICY, decodePolicy, encodePolicy, exportDiscovery,
  OBJECTIVE_LABELS, planDiscovery, type Action, type Objective, type Policy,
} from "../v9Discovery";
import { DISCOVERY_ROUTES, DISCOVERY_SOURCES } from "../v9Routes";
import runIndex from "../../../docs/SDBES/data/V9_DISCOVERY_RUNS.json";
import "../v9.css";

const ACTION_LABELS: Record<Action, string> = { EXPAND: "Expand", SIMPLIFY: "Simplify", SUSPEND: "Suspend", RECOVER: "Recover" };
const inputState = () => {
  const params = new URLSearchParams(window.location.search);
  const selected = params.get("v9route");
  return { policy: decodePolicy(params), selected: DISCOVERY_ROUTES.some(r => r.id === selected) ? selected! : "adaptive-control" };
};
const format = (n: number) => n.toFixed(2).replace(/\.00$/, "");


function DiscoveryRunIndex() {
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("ALL");
  const visible = runIndex.runs.filter(run =>
    (status === "ALL" || status === run.status) &&
    [run.id, run.title, run.kind, ...run.methods, ...run.phases, run.finding, run.lesson, run.limitation]
      .join(" ").toLowerCase().includes(search.trim().toLowerCase())
  );
  const statusLabel = (value: string) => value === "AWAITING_ARTIFACTS" ? "Awaiting original artifacts" :
    value === "ARCHIVED_REPORT" ? "Archived development report" : "Recorded development receipt";
  return <details className="v9-method-notes">
    <summary>Discovery runs and methodological lessons</summary>
    <section aria-label="Discovery run index">
      <p>Read-only index of prior investigations. Pinned receipts remain authoritative. Development records are not new scientific assessments or evidence of general discovery superiority.</p>
      <p><a href="https://github.com/pjrny/DBE_V0/blob/sdbes/v9-discovery-run-index/docs/SDBES/research/README.md" target="_blank" rel="noreferrer">Research library and contribution pilot ↗</a> · Manual reviewed submissions only.</p>
      <label htmlFor="v9-run-search">Search discovery runs</label>
      <input id="v9-run-search" type="search" value={search} onChange={e => setSearch(e.target.value)} placeholder="Method, phase or lesson"/>
      <label htmlFor="v9-run-status">Run record status</label>
      <select id="v9-run-status" value={status} onChange={e => setStatus(e.target.value)}>
        <option value="ALL">All records</option>
        <option value="ARCHIVED_REPORT">Archived development reports</option>
        <option value="RECORDED_DEVELOPMENT_RECEIPT">Recorded development receipts</option>
        <option value="AWAITING_ARTIFACTS">Awaiting original artifacts</option>
      </select>
      <p aria-live="polite">{visible.length} of {runIndex.runs.length} run records</p>
      {visible.map(run => <details className="v9-method-notes" key={run.id}>
        <summary>{run.title} — {statusLabel(run.status)}</summary>
        <div>
          <p><strong>Methods:</strong> {run.methods.join(" · ")}</p>
          <p><strong>Phases:</strong> {run.phases.join(" · ")}. <strong>Exposure:</strong> {run.exposure}</p>
          <p><strong>Recorded finding:</strong> {run.finding}</p>
          <p><strong>Limit:</strong> {run.limitation}</p>
          <p><strong>Methodological lesson:</strong> {run.lesson}</p>
          <p><strong>Next test:</strong> {run.next_test}</p>
          {run.artifacts.length > 0 && <ul>{run.artifacts.map(a => <li key={a.path}>
            <a href={`https://github.com/pjrny/DBE_V0/blob/${a.commit}/${a.path}`} target="_blank" rel="noreferrer">{a.role}: {a.path.split("/").at(-1)} ↗</a>
          </li>)}</ul>}
          {run.status === "AWAITING_ARTIFACTS" && <p>No original trial result admitted. See the <a href="https://github.com/pjrny/DBE_V0/tree/sdbes/v9-discovery-run-index/docs/SDBES/data/v9_discovery_runs/open-problem-trial-001">handoff instructions</a>.</p>}
        </div>
      </details>)}
      {visible.length === 0 && <p>No matching run records.</p>}
    </section>
  </details>;
}

function AffineLab() {
  const [slope, setSlope] = useState(1.5);
  const [target, setTarget] = useState(-.5);
  const [kappa, setKappa] = useState(1);
  const a = .75, oldGamma = .5;
  const response = affineControl(a, slope, target, oldGamma, kappa);
  const px = (g: number) => 52 + (g + 1) * 136;
  const py = (r: number) => 158 - r * 33;
  return <section className="v9-affine" aria-labelledby="v9-affine-title">
    <div className="v9-section-head"><div><span className="v9-eyebrow">A mechanism you can inspect</span><h2 id="v9-affine-title">Move a control, see the reasoning</h2></div><span className="v9-badge">Educational example</span></div>
    <p>With incoming messages held fixed, the TEMPO-BP response has the form <strong>R(γ) = A + Dγ</strong>. This panel illustrates that local algebra; it does not model a research campaign.</p>
    <div className="v9-affine-grid">
      <div className="v9-control-stack">
        <label htmlFor="v9-slope">Control leverage D <span className="v9-output">{format(slope)}</span></label>
        <input id="v9-slope" type="range" min="-2" max="2" step=".1" value={slope} onChange={e => setSlope(Number(e.target.value))}/>
        <label htmlFor="v9-target">Target belief U <span className="v9-output">{format(target)}</span></label>
        <input id="v9-target" type="range" min="-2" max="2" step=".1" value={target} onChange={e => setTarget(Number(e.target.value))}/>
        <label htmlFor="v9-step">Adjustment fraction κ <span className="v9-output">{format(kappa)}</span></label>
        <input id="v9-step" type="range" min="0" max="1" step=".05" value={kappa} onChange={e => setKappa(Number(e.target.value))}/>
        <span className="v9-muted">A = 0.75 · old γ = 0.5 · allowed γ ∈ [−1, 1]</span>
      </div>
      <div>
        <svg viewBox="0 0 400 260" role="img" aria-label={`Frozen-input affine response. Previous belief ${format(response.previous)}, target ${format(target)}, next belief ${format(response.next)}.`}>
          <line x1="52" y1="30" x2="52" y2="226" className="v9-axis"/><line x1="52" y1="226" x2="324" y2="226" className="v9-axis"/>
          {[-2, -1, 0, 1, 2, 3].map(value => <g key={value}><line x1="48" y1={py(value)} x2="52" y2={py(value)} className="v9-axis"/><text x="43" y={py(value) + 3} textAnchor="end">{value}</text></g>)}
          <line x1="52" y1={py(target)} x2="324" y2={py(target)} className="v9-target-line"/>
          <line x1="52" y1={py(a - slope)} x2="324" y2={py(a + slope)} className="v9-response-line"/>
          <circle cx={px(oldGamma)} cy={py(response.previous)} r="6" className="v9-before-dot"/>
          <circle cx={px(response.nextGamma)} cy={py(response.next)} r="7" className="v9-after-dot"/>
          <text x="6" y="20">Belief R</text><text x="45" y="245">−1</text><text x="182" y="245">0</text><text x="320" y="245">1</text><text x="350" y="245">γ</text>
          <text x="330" y={py(target) + 4} className="v9-target-text">Target</text>
        </svg>
        <div className="v9-plot-key"><span><i className="v9-before-key"/>Previous belief</span><span><i className="v9-after-key"/>Next belief</span><span>Dashed line: target</span></div>
      </div>
      <div className="v9-formula-result" aria-live="polite">
        <strong>{!response.controllable ? "No control leverage" : response.reachable ? "Target is reachable in this interval" : "Target lies outside the interval"}</strong>
        <code>{response.controllable ? "γ̄ = clip((U − A) / D, −1, 1)" : "D = 0 ⇒ R(γ) = A"}</code>
        <code>γnew = (1 − κ)γold + κγ̄</code>
        <dl><dt>Projected γ̄</dt><dd>{format(response.projectedGamma)}</dd><dt>Next γ</dt><dd>{format(response.nextGamma)}</dd><dt>Next belief</dt><dd>{format(response.next)}</dd><dt>Distance to target</dt><dd>{format(Math.abs(response.next - target))}</dd></dl>
        <p>{!response.controllable ? "Changing γ cannot change this frozen response. No division is performed." : "Projection minimizes this local target error. Exact landing needs a reachable target and κ = 1; it is not a global convergence guarantee."}</p>
      </div>
    </div>
    <a href={DISCOVERY_SOURCES.tempo.url} target="_blank" rel="noreferrer">Read the TEMPO-BP source ↗</a>
  </section>;
}

function GateLab() {
  const [b, setB] = useState<ScenarioTruth>("UNKNOWN");
  const [alternative, setAlternative] = useState<ScenarioTruth>("UNKNOWN");
  const routeA = evaluateGate("ALL", ["TRUE", b], 1);
  const outcome = evaluateGate("ANY", [routeA, alternative], 1);
  return <section className="v9-gates" aria-labelledby="v9-gates-title">
    <span className="v9-eyebrow">Why one broken path need not end the investigation</span>
    <h2 id="v9-gates-title">Required premises. Alternative routes.</h2>
    <p>Explore a separate, illustrative V3 logic example. Controls change sandbox inputs only.</p>
    <div className="v9-gate-controls">
      <label htmlFor="v9-premise">Premise B in route 1<select id="v9-premise" value={b} onChange={e => setB(e.target.value as ScenarioTruth)}><option value="UNKNOWN">Unknown</option><option value="TRUE">Supported in sandbox</option><option value="FALSE">Fails in sandbox</option></select></label>
      <label htmlFor="v9-alternative">Independent route 2<select id="v9-alternative" value={alternative} onChange={e => setAlternative(e.target.value as ScenarioTruth)}><option value="UNKNOWN">Unknown</option><option value="TRUE">Supported in sandbox</option><option value="FALSE">Fails in sandbox</option></select></label>
    </div>
    <div className="v9-gate-flow" aria-label="Illustrative derivation with AND premises and OR routes">
      <div className="v9-route-premises"><span>Premise A: TRUE</span><span>Premise B: {b}</span></div>
      <div className="v9-gate-node"><b>ALL</b><span>Route 1: {routeA}</span></div>
      <div className="v9-gate-node"><b>ANY</b><span>Route 1 or route 2</span><span>Route 2: {alternative}</span></div>
      <div className={`v9-gate-outcome state-${outcome}`}><span>Sandbox result</span><strong aria-live="polite">{outcome}</strong></div>
    </div>
    <p className="v9-gate-note">Route 2: <strong>{alternative}</strong>. An unsupported route leaves the conclusion unknown unless another valid route survives. A failed search is not a failed premise.</p>
  </section>;
}

export function DiscoveryWorkbench() {
  const [state, setState] = useState(inputState);
  const [query, setQuery] = useState("");
  const [copyStatus, setCopyStatus] = useState("");
  useEffect(() => {
    const onPop = () => setState(inputState());
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, []);
  const update = (next: typeof state, push = false) => {
    setState(next);
    const params = encodePolicy(next.policy, next.selected, new URLSearchParams(window.location.search));
    window.history[push ? "pushState" : "replaceState"](null, "", `${window.location.pathname}?${params}`);
    setCopyStatus("");
  };
  const change = <K extends keyof Policy>(key: K, value: Policy[K]) => update({ ...state, policy: { ...state.policy, [key]: value } });
  const plan = useMemo(() => planDiscovery(DISCOVERY_ROUTES, state.policy), [state.policy]);
  const selected = DISCOVERY_ROUTES.find(r => r.id === state.selected)!;
  const decision = plan.decisions.find(d => d.routeId === selected.id)!;
  const visible = plan.decisions.map(d => DISCOVERY_ROUTES.find(r => r.id === d.routeId)!).filter(r => `${r.title} ${r.domain} ${r.hypothesis} ${r.sources.map(s => s.title).join(" ")}`.toLowerCase().includes(query.toLowerCase()));
  const counts = (action: Action) => plan.decisions.filter(d => d.action === action).length;
  const exportPlan = () => {
    const content = JSON.stringify(exportDiscovery(DISCOVERY_ROUTES, state.policy, state.selected), null, 2);
    const url = URL.createObjectURL(new Blob([content], { type: "application/json" }));
    const a = document.createElement("a"); a.href = url; a.download = "sdbes-v9-discovery-preview.json"; a.click(); URL.revokeObjectURL(url);
  };
  const copyLink = async () => {
    const params = encodePolicy(state.policy, state.selected, new URLSearchParams(window.location.search));
    const url = `${window.location.origin}${window.location.pathname}?${params}`;
    window.history.replaceState(null, "", `${window.location.pathname}?${params}`);
    try { await navigator.clipboard.writeText(url); setCopyStatus("Preview link copied"); }
    catch { setCopyStatus("Copy the current address to share this preview"); }
  };
  return <main className="v9-workbench">
    <div className="v9-intro">
      <div><span className="v9-eyebrow">SDBES · Discovery Workbench · V9 pilot</span><h1>Find the next useful connection.</h1><p>Choose a question, inspect the dependency, and see why an investigation should expand, simplify, suspend, or recover.</p></div>
      <div className="v9-intro-actions"><span className="v9-mode">Planning preview</span><button className="button" onClick={exportPlan}>Export this plan</button><button className="button" onClick={copyLink}>Copy preview link</button><span role="status">{copyStatus}</span></div>
    </div>
    <div className="v9-scope-note"><strong>Source papers are real. These campaign inputs are illustrative.</strong><span>Work units, audit counts and waiting ages below are examples. No investigation runs, evidence changes, or certified eliminations occur.</span></div>
    <ol className="v9-system-path" aria-label="Discovery engine within the wider SDBES system">
      <li><span>01</span><strong>Source ledger</strong><small>Version and preserve</small></li><li><span>02</span><strong>Scoped claims</strong><small>Separate F · E · A</small></li><li className="active"><span>03</span><strong>Discovery routes</strong><small>Plan and explain</small></li><li><span>04</span><strong>Independent tests</strong><small>Check the result</small></li><li><span>05</span><strong>Capabilities</strong><small>Update only with evidence</small></li>
    </ol>
    <section className="v9-policy" aria-labelledby="v9-policy-title">
      <div className="v9-section-head"><div><span className="v9-eyebrow">Research policy, never a truth score</span><h2 id="v9-policy-title">Set the next campaign’s priorities</h2></div><button className="v9-reset" onClick={() => { update({ policy: { ...DEFAULT_POLICY }, selected: "adaptive-control" }, true); setQuery(""); }}>Reset preview</button></div>
      <div className="v9-policy-controls">
        <label className="v9-objective" htmlFor="v9-objective">Objective<select id="v9-objective" value={state.policy.objective} onChange={e => change("objective", e.target.value as Objective)}>{Object.entries(OBJECTIVE_LABELS).map(([key, label]) => <option value={key} key={key}>{label}</option>)}</select></label>
        <div><label htmlFor="v9-budget">Campaign budget <span className="v9-output">{state.policy.budget} units</span></label><input type="range" id="v9-budget" min="12" max="240" step="1" value={state.policy.budget} onChange={e => change("budget", Number(e.target.value))}/><small>Finite illustrative work, including checking.</small></div>
        <div><label htmlFor="v9-exploration">Exploration reserve <span className="v9-output">{state.policy.explorationPercent}%</span></label><input type="range" id="v9-exploration" min="15" max="40" step="1" value={state.policy.explorationPercent} onChange={e => change("explorationPercent", Number(e.target.value))}/><small>15% minimum is a pilot policy choice.</small></div>
        <div><label htmlFor="v9-audits">Audit breadth before a simplification trial <span className="v9-output">{state.policy.minimumAudits}</span></label><input type="range" id="v9-audits" min="1" max="100" step="1" value={state.policy.minimumAudits} onChange={e => change("minimumAudits", Number(e.target.value))}/><small>Illustrative independent families. Count alone supplies no passing audit outcome.</small></div>
      </div>
      <div className="v9-policy-footer"><label><input type="checkbox" checked={state.policy.revisitDormant} onChange={e => change("revisitDormant", e.target.checked)}/> Revisit dormant routes</label><span>20% is reserved for independent checking. Unused reserves remain unspent.</span></div>
      <div className="v9-allocation" aria-label="Illustrative budget allocation">
        {(["directed", "exploration", "verification"] as const).map(lane => <div key={lane} className={`v9-budget-${lane}`}><div><strong>{lane === "verification" ? "Independent checking" : lane === "directed" ? "Directed research" : "Protected exploration"}</strong><span>{plan.used[lane]} / {plan.limits[lane]} units planned</span></div><meter min={0} max={Math.max(1, plan.limits[lane])} value={plan.used[lane]} aria-label={`${lane} planned work`}/></div>)}
      </div>
    </section>
    <div className="v9-campaign-summary" aria-live="polite"><strong>{plan.totalPlanned} of {state.policy.budget} units planned</strong><span>{plan.complete ? "All example routes fit" : "Some routes remain suspended"}</span>{(["EXPAND", "SIMPLIFY", "SUSPEND", "RECOVER"] as Action[]).map(action => <span className={`v9-action action-${action}`} key={action}>{ACTION_LABELS[action]} <b>{counts(action)}</b></span>)}</div>
    <div className="v9-main-grid">
      <section className="v9-route-list" aria-labelledby="v9-routes-title">
        <div className="v9-list-heading"><h2 id="v9-routes-title">Candidate connections</h2><span>{visible.length} / {DISCOVERY_ROUTES.length}</span></div>
        <label className="v9-route-search"><span className="sr-only">Search candidate connections</span><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search connections or source methods"/></label>
        <div className="v9-route-cards">{visible.length === 0 ? <p className="v9-empty">No matching routes. Clear the search to review all retained candidates.</p> : visible.map(route => {
          const d = plan.decisions.find(x => x.routeId === route.id)!;
          return <button key={route.id} className={`v9-route-card ${state.selected === route.id ? "selected" : ""}`} aria-pressed={state.selected === route.id} onClick={() => update({ ...state, selected: route.id }, true)}>
            <span className="v9-card-top"><span>{route.lane === "exploration" ? "Protected exploration" : "Directed question"}</span><span className={`v9-action action-${d.action}`}>{ACTION_LABELS[d.action]}</span></span><strong>{route.title}</strong><span className="v9-card-domain">{route.domain}</span><span className="v9-card-foot">{route.work} research + {route.verificationWork} checking units<span>{route.dormant ? "Previously dormant" : "Open question"}</span></span>
          </button>;
        })}</div>
        <p className="v9-list-note">Ordering reflects an explicit pilot objective. All routes remain available, including low-priority and suspended routes.</p>
      </section>
      <section className="v9-route-inspector" aria-labelledby="v9-inspector-title">
        <span className="v9-eyebrow">Selected connection · Transfer hypothesis</span><h2 id="v9-inspector-title">{selected.title}</h2>
        <p className="v9-hypothesis">{selected.hypothesis}</p>
        <div className={`v9-decision action-${decision.action}`}><div><span>Preview recommendation</span><strong>{ACTION_LABELS[decision.action]}</strong></div><p>{decision.reason}</p></div>
        <div className="v9-inspector-grid"><section><h3>Which bottleneck?</h3><p>{selected.bottleneck}</p></section><section><h3>What would test this?</h3><p>{selected.nextTest}</p></section><section><h3>What would challenge it?</h3><p>{selected.falsifier}</p></section><section><h3>When should it reopen?</h3><p>{decision.reopen}</p></section></div>
        {selected.simplifying && <div className="v9-audit-note"><strong>Small-data caution</strong><p>{selected.auditFamilies} illustrative audit families / {state.policy.minimumAudits} required by this preview. Even a passing finite audit supports only a scoped, reversible substitution. It cannot authorize deletion of evidence or certify a universal identity.</p></div>}
        <div className="v9-evidence-status"><strong>Scientific transfer status: UNKNOWN</strong><span>The proposed research application remains untested. Scheduling it does not promote its formal, empirical, or applied evidence.</span></div>
        <h3>Source methods to inspect</h3><ul className="v9-source-list">{selected.sources.map(s => <li key={s.id}><span>SOURCE_REPORTED</span><a href={s.url} target="_blank" rel="noreferrer">{s.title} ↗</a><small>{s.id}</small></li>)}</ul>
      </section>
    </div>
    <DiscoveryRunIndex/>
    <GateLab/>
    <AffineLab/>
    <details className="v9-method-notes"><summary>How this preview makes decisions</summary><div><p>This is a deterministic planning example, limited to 128 routes. Every planned test reserves positive research and checking work. Exploration is considered first within its separate reserve, with older routes first; directed work follows a declared objective order. Ties use route IDs. Unspent reserves do not migrate silently.</p><p>Objective changes recommend reassessment. Dormant routes recommend recovery when enabled. The simplification threshold changes whether to extend an audit or test a reversible substitution. Any unfunded work is suspended with a reopen condition; it is never called false.</p><p>Sliders and exported plans cannot issue certificates, run scientific models, modify the source ledger, or claim a discovery advantage. A real executor, measured resource accounting, domain verifiers and held-out evaluation are later integration gates.</p><p>The logic and affine panels are separate educational sandboxes. Their controls do not enter the campaign planner and are not included in the exported plan.</p></div></details>
  </main>;
}
