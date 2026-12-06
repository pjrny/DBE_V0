import { describe, expect, it } from "vitest";
import { affineControl, decodePolicy, DEFAULT_POLICY, encodePolicy, exportDiscovery, planDiscovery, type Policy, type Route } from "./v9Discovery";
import { DISCOVERY_ROUTES } from "./v9Routes";

describe("V9 bounded planning preview", () => {
  it("never spends beyond any reserve across all allowed budgets and exploration settings", () => {
    for (let budget = 12; budget <= 240; budget++) for (const explorationPercent of [15, 20, 40]) {
      const plan = planDiscovery(DISCOVERY_ROUTES, { ...DEFAULT_POLICY, budget, explorationPercent });
      expect(plan.totalPlanned).toBeLessThanOrEqual(budget);
      for (const lane of ["directed", "exploration", "verification"] as const) {
        expect(plan.used[lane]).toBeLessThanOrEqual(plan.limits[lane]);
        expect(plan.remaining[lane]).toBeGreaterThanOrEqual(0);
      }
      expect(plan.decisions).toHaveLength(DISCOVERY_ROUTES.length);
      for (const d of plan.decisions) expect(d.evidenceStatus).toBe("TRANSFER_HYPOTHESIS");
    }
  });

  it("suspends uncheckable work without deleting inputs or calling them false", () => {
    const source = JSON.stringify(DISCOVERY_ROUTES);
    const plan = planDiscovery(DISCOVERY_ROUTES, { ...DEFAULT_POLICY, budget: 12 });
    expect(plan.complete).toBe(false);
    expect(plan.decisions.filter(d => d.action === "SUSPEND").length).toBeGreaterThan(0);
    expect(plan.decisions.every(d => d.reopen.length > 0)).toBe(true);
    expect(JSON.stringify(DISCOVERY_ROUTES)).toBe(source);
  });

  it("extends a small audit before recommending a reversible simplification", () => {
    const p = { ...DEFAULT_POLICY, budget: 240 };
    expect(planDiscovery(DISCOVERY_ROUTES, p).decisions.find(d => d.routeId === "operator-simplification")?.action).toBe("EXPAND");
    const next = planDiscovery(DISCOVERY_ROUTES, { ...p, minimumAudits: 12 }).decisions.find(d => d.routeId === "operator-simplification")!;
    expect(next.action).toBe("SIMPLIFY");
    expect(next.reason).toMatch(/sample agreement is not equivalence/);
    expect(next.evidenceStatus).toBe("TRANSFER_HYPOTHESIS");
  });

  it("reassesses a stale objective and honors an explicit pause on recovery", () => {
    const changed = planDiscovery(DISCOVERY_ROUTES, { ...DEFAULT_POLICY, budget: 240, objective: "transfer" });
    expect(changed.decisions.find(d => d.routeId === "adaptive-control")?.action).toBe("RECOVER");
    const paused = planDiscovery(DISCOVERY_ROUTES, { ...DEFAULT_POLICY, budget: 240, revisitDormant: false });
    expect(paused.decisions.find(d => d.routeId === "rare-bridge")?.action).toBe("SUSPEND");
    expect(paused.decisions.find(d => d.routeId === "rare-bridge")?.reason).toMatch(/remain retained/);
  });

  it("preserves exploration capacity and produces stable results independent of input order", () => {
    const plan = planDiscovery(DISCOVERY_ROUTES, DEFAULT_POLICY);
    expect(plan.used.exploration).toBeGreaterThan(0);
    expect(plan.limits.exploration).toBeGreaterThanOrEqual(DEFAULT_POLICY.budget * .15);
    expect(planDiscovery([...DISCOVERY_ROUTES].reverse(), DEFAULT_POLICY)).toEqual(plan);
  });

  it("rejects unbounded or malformed work before producing a plan", () => {
    expect(() => planDiscovery(DISCOVERY_ROUTES, { ...DEFAULT_POLICY, budget: Infinity })).toThrow();
    expect(() => planDiscovery(DISCOVERY_ROUTES, { ...DEFAULT_POLICY, explorationPercent: 0 })).toThrow();
    expect(() => planDiscovery([{ ...DISCOVERY_ROUTES[0], work: 0 }], DEFAULT_POLICY)).toThrow();
    expect(() => planDiscovery([{ ...DISCOVERY_ROUTES[0], verificationWork: NaN }], DEFAULT_POLICY)).toThrow();
    expect(() => planDiscovery([DISCOVERY_ROUTES[0], DISCOVERY_ROUTES[0]], DEFAULT_POLICY)).toThrow();
    const tooMany: Route[] = Array.from({ length: 129 }, (_, i) => ({ ...DISCOVERY_ROUTES[0], id: String(i) }));
    expect(() => planDiscovery(tooMany, DEFAULT_POLICY)).toThrow(/capacity/);
  });

  it("round-trips a shareable policy and contains malformed URL input", () => {
    const p = { ...DEFAULT_POLICY, budget: 153, minimumAudits: 42, explorationPercent: 35, revisitDormant: false };
    expect(decodePolicy(encodePolicy(p, "rare-bridge"))).toEqual(p);
    expect(decodePolicy(new URLSearchParams("v9budget=NaN&v9explore=-10&v9goal=toString&v9audits=10000"))).toEqual({ ...DEFAULT_POLICY, explorationPercent: 15, minimumAudits: 100 });
  });

  it("rejects inherited enum keys and coerced raw inputs at the typed API boundary", () => {
    for (const objective of ["toString", "constructor", "__proto__", ["latency"]]) {
      const raw = { ...DEFAULT_POLICY, objective } as unknown as Policy;
      expect(() => planDiscovery(DISCOVERY_ROUTES, raw)).toThrow(/objective/);
    }
    for (const patch of [{ lastObjective: "toString" }, { lastObjective: ["latency"] }, { id: 7 }, { dormant: "false" }, { simplifying: 1 }]) {
      const raw = { ...DISCOVERY_ROUTES[0], ...patch } as unknown as Route;
      expect(() => planDiscovery([raw], DEFAULT_POLICY)).toThrow();
    }
  });

  it("exports reproducible inputs and outcomes with the simulation boundary", () => {
    const snapshot = exportDiscovery(DISCOVERY_ROUTES, DEFAULT_POLICY, "adaptive-control");
    expect(snapshot.illustrative).toBe(true);
    expect(snapshot.mode).toBe("SHADOW_PREVIEW");
    expect(planDiscovery(snapshot.inputs, snapshot.policy)).toEqual(snapshot.plan);
    expect(snapshot.inputs[0]).not.toBe(DISCOVERY_ROUTES[0]);
    expect(snapshot.inputs.flatMap(r => r.sources).every(s => s.url.startsWith("https://"))).toBe(true);
  });
});

describe("frozen-input affine-control explanation", () => {
  it("lands exactly on a reachable target at a full step, including negative slopes", () => {
    expect(affineControl(.75, 1.5, -.5, .5, 1).next).toBeCloseTo(-.5);
    expect(affineControl(.75, -1.5, -.5, .5, 1).next).toBeCloseTo(-.5);
  });
  it("clips an unreachable target and reports the limit", () => {
    const r = affineControl(1, .5, -4, .5, 1);
    expect(r.reachable).toBe(false);
    expect(r.projectedGamma).toBe(-1);
    expect(r.next).toBe(.5);
  });
  it("handles zero leverage without division and does not promise exact partial-step landing", () => {
    const zero = affineControl(.75, 0, -.5, .5, 1);
    expect(zero.controllable).toBe(false);
    expect(zero.idealGamma).toBeNull();
    expect(zero.next).toBe(.75);
    expect(affineControl(.75, 1.5, -.5, .5, .5).next).not.toBeCloseTo(-.5);
    expect(() => affineControl(.75, 1, 0, 2, .5)).toThrow();
    expect(() => affineControl(Number.MAX_VALUE, Number.MAX_VALUE, 0, 1, 1)).toThrow(/overflow/);
  });
});
