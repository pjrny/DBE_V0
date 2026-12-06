/** A bounded planning preview. No scientific assessment or solver executes here. */
export const DISCOVERY_VERSION = "SDBES.V9.WorkbenchPilot.1";
export const MAX_PLANNING_ROUTES = 128;
export type Objective = "latency" | "reliability" | "transfer";
export type Action = "EXPAND" | "SIMPLIFY" | "SUSPEND" | "RECOVER";
export type Lane = "directed" | "exploration";
export type Source = { id: string; title: string; url: string; status: "SOURCE_REPORTED" };
export type Route = {
  id: string; title: string; domain: string; hypothesis: string;
  bottleneck: string; nextTest: string; falsifier: string;
  sources: Source[]; lane: Lane; dormant: boolean; age: number;
  lastObjective: Objective; simplifying: boolean; auditFamilies: number;
  work: number; verificationWork: number;
  claimStatus: "TRANSFER_HYPOTHESIS"; dataKind: "ILLUSTRATIVE_PLANNING_INPUTS";
};
export type Policy = {
  objective: Objective; budget: number; explorationPercent: number;
  minimumAudits: number; revisitDormant: boolean;
};
export type Decision = {
  routeId: string; action: Action; intendedAction: Exclude<Action, "SUSPEND">;
  lane: Lane; reason: string; work: number; verificationWork: number;
  reopen: string; evidenceStatus: "TRANSFER_HYPOTHESIS";
};
export type Plan = {
  mode: "SHADOW_PREVIEW"; decisions: Decision[];
  limits: { directed: number; exploration: number; verification: number };
  used: { directed: number; exploration: number; verification: number };
  remaining: { directed: number; exploration: number; verification: number };
  totalPlanned: number; complete: boolean;
};
export const DEFAULT_POLICY: Policy = {
  objective: "latency", budget: 90, explorationPercent: 20,
  minimumAudits: 20, revisitDormant: true,
};
export const OBJECTIVE_LABELS: Record<Objective, string> = {
  latency: "Bound the time to a useful result",
  reliability: "Reduce unsupported decisions",
  transfer: "Find connections across domains",
};
const ORDER: Record<Objective, readonly string[]> = {
  latency: ["bounded-search", "adaptive-control", "sparse-interface", "operator-simplification", "decision-uncertainty", "trajectory-reuse"],
  reliability: ["decision-uncertainty", "operator-simplification", "bounded-search", "adaptive-control", "sparse-interface", "trajectory-reuse"],
  transfer: ["trajectory-reuse", "decision-uncertainty", "sparse-interface", "adaptive-control", "operator-simplification", "bounded-search"],
};

export function validatePolicy(p: Policy): void {
  if (typeof p.objective !== "string" || !Object.hasOwn(OBJECTIVE_LABELS, p.objective)) throw Error("Unknown research objective");
  if (!Number.isInteger(p.budget) || p.budget < 12 || p.budget > 240) throw Error("Budget must be 12–240 work units");
  if (!Number.isInteger(p.explorationPercent) || p.explorationPercent < 15 || p.explorationPercent > 40) throw Error("Exploration reserve must be 15–40 percent");
  if (!Number.isInteger(p.minimumAudits) || p.minimumAudits < 1 || p.minimumAudits > 100) throw Error("Audit requirement must be 1–100 independent families");
  if (typeof p.revisitDormant !== "boolean") throw Error("Recovery policy must be boolean");
}

function validateRoutes(routes: readonly Route[]): void {
  if (routes.length > MAX_PLANNING_ROUTES) throw Error("Planning capacity exceeded; narrow the campaign explicitly");
  const ids = new Set<string>();
  for (const r of routes) {
    if (typeof r.id !== "string" || !r.id.trim() || ids.has(r.id)) throw Error("Route IDs must be unique and nonempty");
    ids.add(r.id);
    if (![r.work, r.verificationWork].every(x => Number.isInteger(x) && x > 0)) throw Error("Every route requires finite positive work and verification reservations");
    if (!Number.isInteger(r.age) || r.age < 0 || !Number.isInteger(r.auditFamilies) || r.auditFamilies < 0) throw Error("Invalid audit or waiting count");
    if (r.lane !== "directed" && r.lane !== "exploration") throw Error("Unknown allocation lane");
    if (typeof r.lastObjective !== "string" || !Object.hasOwn(OBJECTIVE_LABELS, r.lastObjective)) throw Error("Unknown previous objective");
    if (typeof r.dormant !== "boolean" || typeof r.simplifying !== "boolean") throw Error("Route workflow flags must be boolean");
    if (r.claimStatus !== "TRANSFER_HYPOTHESIS" || r.dataKind !== "ILLUSTRATIVE_PLANNING_INPUTS") throw Error("Pilot accepts labeled transfer hypotheses only");
  }
}

/** Deterministic, finite two-lane allocation with a separate checking reserve. */
export function planDiscovery(routes: readonly Route[], policy: Policy): Plan {
  validatePolicy(policy); validateRoutes(routes);
  const verification = Math.ceil(policy.budget * .2);
  const exploration = Math.ceil(policy.budget * policy.explorationPercent / 100);
  const limits = { directed: policy.budget - verification - exploration, exploration, verification };
  const used = { directed: 0, exploration: 0, verification: 0 };
  const order = ORDER[policy.objective];
  const rank = (r: Route) => { const i = order.indexOf(r.id); return i < 0 ? order.length : i; };
  const ordered = [...routes].sort((a, b) => {
    // Reserve exploration before directing the rest; older exploration routes come first.
    if (a.lane !== b.lane) return a.lane === "exploration" ? -1 : 1;
    const primary = a.lane === "exploration" ? b.age - a.age : rank(a) - rank(b);
    return primary || a.id.localeCompare(b.id, "en");
  });
  const decisions: Decision[] = ordered.map(r => {
    const changed = r.lastObjective !== policy.objective;
    const intendedAction: Exclude<Action, "SUSPEND"> = r.dormant || changed ? "RECOVER" :
      r.simplifying && r.auditFamilies >= policy.minimumAudits ? "SIMPLIFY" : "EXPAND";
    const reason = changed ? "The objective changed; reassess the old disposition before reusing it." :
      r.dormant ? "Reopen the retained route and run its missing test." :
      intendedAction === "SIMPLIFY" ? "The illustrative audit-breadth threshold is met. Fund a simplification trial; count alone supplies no passing outcome, and sample agreement is not equivalence." :
      r.simplifying ? `Only ${r.auditFamilies} illustrative audit families are available; ${policy.minimumAudits} are required by this pilot policy. Expand the audit before substitution.` :
      "Fund the next bounded test, then check its result independently.";
    const base = {
      routeId: r.id, intendedAction, lane: r.lane, reopen: "New objective, source, assumption, representation, verifier, tolerance, or budget triggers reassessment.",
      evidenceStatus: r.claimStatus,
    };
    if (r.dormant && !policy.revisitDormant) return { ...base, action: "SUSPEND", reason: "Recovery is paused by the preview policy. The route and its sources remain retained.", work: 0, verificationWork: 0 };
    if (used[r.lane] + r.work > limits[r.lane]) return { ...base, action: "SUSPEND", reason: `The ${r.lane} allocation cannot fit this test. Keep it dormant with an explicit reopen condition.`, work: 0, verificationWork: 0 };
    if (used.verification + r.verificationWork > limits.verification) return { ...base, action: "SUSPEND", reason: "The independent-checking reserve is insufficient. Suspend before spending uncheckable research work.", work: 0, verificationWork: 0 };
    used[r.lane] += r.work;
    used.verification += r.verificationWork;
    return { ...base, action: intendedAction, reason, work: r.work, verificationWork: r.verificationWork };
  });
  return {
    mode: "SHADOW_PREVIEW", decisions, limits, used,
    remaining: { directed: limits.directed - used.directed, exploration: limits.exploration - used.exploration, verification: limits.verification - used.verification },
    totalPlanned: used.directed + used.exploration + used.verification,
    complete: decisions.every(d => d.action !== "SUSPEND"),
  };
}

export function decodePolicy(params: URLSearchParams): Policy {
  const number = (key: string, fallback: number, min: number, max: number) => {
    const raw = params.get(key); if (!raw || raw.trim() === "") return fallback;
    const n = Number(raw); return Number.isFinite(n) ? Math.min(max, Math.max(min, Math.round(n))) : fallback;
  };
  const objective = params.get("v9goal");
  return {
    objective: objective && Object.hasOwn(OBJECTIVE_LABELS, objective) ? objective as Objective : DEFAULT_POLICY.objective,
    budget: number("v9budget", DEFAULT_POLICY.budget, 12, 240),
    explorationPercent: number("v9explore", DEFAULT_POLICY.explorationPercent, 15, 40),
    minimumAudits: number("v9audits", DEFAULT_POLICY.minimumAudits, 1, 100),
    revisitDormant: params.get("v9recover") !== "0",
  };
}
export function encodePolicy(policy: Policy, selectedId: string, original = new URLSearchParams()): URLSearchParams {
  validatePolicy(policy);
  const p = new URLSearchParams(original);
  p.set("surface", "discovery"); p.set("v9goal", policy.objective); p.set("v9budget", String(policy.budget));
  p.set("v9explore", String(policy.explorationPercent)); p.set("v9audits", String(policy.minimumAudits));
  p.set("v9recover", policy.revisitDormant ? "1" : "0"); p.set("v9route", selectedId);
  return p;
}
export function exportDiscovery(routes: readonly Route[], policy: Policy, selectedId: string) {
  return {
    schema: DISCOVERY_VERSION, mode: "SHADOW_PREVIEW", illustrative: true,
    selectedRouteId: selectedId, policy: { ...policy },
    sourceFoundationCommit: "f414a584b0a03412341a46f0cf0639619458471c",
    inputs: routes.map(r => ({ ...r, sources: r.sources.map(s => ({ ...s })) })),
    plan: planDiscovery(routes, policy),
    limitations: ["Work units, waiting ages and audit-family counts are illustrative.", "No source evidence is changed; no campaign is executed.", "No empirical or formal equivalence certificate is issued.", "The 15% exploration floor and 20% checking reserve are pilot choices, not scientific estimates."],
  };
}

/** Educational frozen-input affine response, independent of all policy decisions. */
export function affineControl(a: number, slope: number, target: number, oldGamma: number, kappa: number, min = -1, max = 1) {
  if (![a, slope, target, oldGamma, kappa, min, max].every(Number.isFinite) || min > max || oldGamma < min || oldGamma > max || kappa < 0 || kappa > 1) throw Error("Invalid affine-control input");
  const previous = a + slope * oldGamma;
  if (!Number.isFinite(previous)) throw Error("Affine response overflow");
  if (slope === 0) return { controllable: false, idealGamma: null, projectedGamma: oldGamma, nextGamma: oldGamma, previous, next: previous, reachable: target === a };
  const idealGamma = (target - a) / slope;
  if (!Number.isFinite(idealGamma)) throw Error("Affine parameter overflow");
  const projectedGamma = Math.min(max, Math.max(min, idealGamma));
  const nextGamma = (1 - kappa) * oldGamma + kappa * projectedGamma;
  const next = a + slope * nextGamma;
  if (!Number.isFinite(nextGamma) || !Number.isFinite(next)) throw Error("Affine response overflow");
  return { controllable: true, idealGamma, projectedGamma, nextGamma, previous, next, reachable: idealGamma >= min && idealGamma <= max };
}
