# DBE mathematical substrate — elementary proof starters

**Status:** informal derivations written for independent review; not machine-checked, not novel theorems, not verified implementation properties. Each supplies a narrow foundation for a remaining research or implementation obligation in [catalog.json](catalog.json). In every case, translating the theorem into the actual system is a separate obligation.

## L1 — Context-scoped observational equivalence (DBE-M001)

Let D be a fixed domain and let f_j:D→Y_j be the declared total deterministic consumers for one fixed context. Define x~y iff f_j(x)=f_j(y) for every j.

Reflexivity, symmetry and transitivity follow componentwise from equality. Define g_j([x])=f_j(x). This is well-defined because all representatives of [x] agree on f_j. Hence f_j=g_j∘π where π sends x to its equivalence class.

**Limit:** a consumer omitted from the family, a changed domain/context, or resource differences not modeled in the consumers are not covered. The existence of this quotient does not give a computable equivalence test for arbitrary programs. Actual witnesses and consumer completeness remain to be established.

## L2 — Certified pruning (DBE-M002)

Let S be a nonempty finite feasible set, F:S→R a fixed maximization objective, and D_s⊆S the feasible descendants of a search node. Suppose U_s is an upper bound for every F(x) with x∈D_s, and y∈S is independently verified feasible with L=F(y). If U_s<L, then every x∈D_s has F(x)≤U_s<L≤max_{z∈S} F(z). None maximizes F. Pruning D_s cannot remove a global maximizer.

**Limit:** the bound must cover descendants, not just the current node; the incumbent must be feasible under the same context; equality does not justify removing ties. The result concerns this objective, not a route's future scientific value. An objective or assumption change invalidates the decision until rechecked.

## L3 — Incremental recomputation (DBE-M003)

Consider a fixed finite directed acyclic graph (DAG). Nodes are deterministic pure functions of their declared parents and local inputs. Assume stored values were correct for the old inputs. Seed the affected set with every directly changed input or node function and close it under downstream reachability. Retain values outside that closure; recompute inside it in topological order.

By induction on a topological ordering, each retained node has unchanged local input/function and no changed ancestor, so its value equals full recomputation on updated inputs. At each recomputed node, all parents already have the same values as full recomputation and its updated local inputs/function are the same. Determinism gives the same output. Thus all node values equal full recomputation.

**Limit:** fixed graph, complete dependencies, correct prior snapshot and seeded changes. Dynamic edges, cycles, hidden state, nondeterminism and side effects need separate contracts. This does not establish equivalence for the full V3 structural semantics without checking the actual evaluation representation.

## L4 — Geometric tail enclosure (DBE-M004)

Let (a_n) be a sequence in a complete normed space indexed by n≥0 and suppose ||a_n||≤A q^n for A≥0 and 0<q<1. For m>N, the triangle inequality gives

```text
|| sum_{n=N+1}^m a_n || ≤ A sum_{n=N+1}^m q^n
                       ≤ A q^(N+1)/(1-q).
```

The right side tends to zero as N increases. Partial sums are Cauchy and converge by completeness. Taking m to infinity and using norm continuity yields the same upper bound on the omitted infinite tail.

**Limit:** the uniform bound must be established for every term in the stated domain. Empirical exponential-looking decay does not establish it. A small tail in one norm does not imply a small downstream error without an explicit propagation contract. Approximation is not exact termination.

## Independent validation next

Review the natural-language statements, select a pinned proof toolchain or other independent checker and formalize the statements without weakening assumptions. Record successful and failed checks and compare the theorem's scope to actual implementation domains. Do not mark these starters as machine-checked or independently accepted until that work is completed.
