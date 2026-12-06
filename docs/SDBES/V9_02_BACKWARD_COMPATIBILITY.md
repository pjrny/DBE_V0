# SDBES V9 — 02 Backward compatibility audit

Status: source and interface inventory verified at 6f721bdef3cd2e24d9db4c2049352ed62c98282d; not a full executable audit. Do not change the frozen base. DBE-S and default-branch fusion simulator are separate systems.

| Version | Located source | Reuse / gap |
|---|---|---|
| V1 | V1_TYPED_EVIDENCE_DEPENDENCY_LEDGER.md | Preserve immutable typed evidence, scope and direction. Full migration audit pending. |
| V2 | V2_CLAIM_EVALUATION_RULES.md, V2_CLAIM_INTAKE_TEMPLATE.json | Preserve evidence-type-specific assessment and negative results. |
| V3 | V3_DEPENDENCY_MATHEMATICS_STRUCTURAL_SEMANTICS.md, V3_STRUCTURAL_SCHEMA_TEMPLATE.json, tests/sdbes_v3_core_logic_checks.py | Extend ALL/ANY/k-of-n, alternative routes, four-/three-valued semantics and SCC handling; no automatic causal inference. |
| V4 R2 | V4_R2_CAUSAL_DYNAMICS_MODEL_COMPOSITION.md, V4_R2_SCHEMA_TEMPLATE.json, sdbes/v4.py | Source inspected for ResearchTest, DecisionRule, MilestoneBinding, EvidenceObject, MultiFidelityModelFamily, PromotionRule, ResourceBalance and model authorization. Reuse; do not alter model scope. |
| V5/V6 R2 | V5_V6_R2_EVIDENCE_WORKBENCH.md, sdbes/v5_v6.py | Source documents read-only pilot, 90 staging concepts, 10 reviewed relations, 13 separate program claims, missing source reconciliation. Explicit simplification/dormancy rule is AIRBD predecessor. Existing source validator functions inspected. Ranking/pruning/model execution not authorized by V5/V6. |
| V7 | V7_OBSERVATORY_SCALE_STRESS_TEST.md, sdbes/v7.py, data/v7_observatory_snapshot/ | Existing validator and stress-report functions inspected. Preserve October snapshot and defects; December separate intake. |
| V8 | V8_COMPLETE_RELEASE.md, V8_MULTIDIMENSIONAL_KNOWLEDGE_UNIVERSE.md, data/V8_VIEW_RECORDS.json, navigator/ | Strict registry verified empty: verification_activities, claim_profiles, structural_graphs, registered_model_cards. Keep 90 concept IDs; visual sandbox does not certify scientific facts. |
| V9 | No V9 documents in base docs/SDBES listing and no V9 branch found before this draft | Add contracts as reviewable changes only. |

Source module blob IDs: v4.py 983539086ee0b4f03bff3ce51513ad0c63841cd2; v5_v6.py 911fd8b68be42d3eeec68e0f5980af533e7f4420; v7.py 4f98d9134f9fcd910409be010988573eba0e3eb2; V8 registry 053deba10ba7457da53060038a10536360ef3604; frozen 15-case fixture 0314b459d94d8b4efd2efd2f5e4362601f115c23. All source links can be resolved at pinned base commit.

## Required migration and regression checks
Use versioned adapters, no mutation of V1–V8 records. Check legacy round-trip, unknown preservation, exact scope and unit preservation, no false promotion, gate parity, alternate proof survival, source/hash resolvability, original adverse evidence, no new scientific graphs without receipts. AIRBD must preserve protected evidence across cache eviction/dormancy, restore archived candidates, and invalidate scoped decisions on context or operator changes. Existing 10 paper + 5 system cases are regression-only; compare old and new conclusions and classify changes under existing UNEXPECTED_REGRESSION rule. A new evidence event is required for justified change.

Commands from README to execute on the appropriate checkout before implementation release: python tests/sdbes_v3_core_logic_checks.py; python tests/sdbes_v4_r2_core_logic_checks.py; python tests/sdbes_v1_v4_regression.py; python tests/sdbes_v4_r2_requirement_audit.py; python scripts/build_v5_v6_assets.py; python tests/sdbes_v5_v6_integrity_checks.py; python tests/sdbes_v7_stress_checks.py; python -m pytest -q tests/test_sdbes_v4_r2.py tests/test_sdbes_v1_v4_regression.py tests/test_sdbes_v4_r2_requirement_audit.py tests/test_sdbes_v5_v6.py tests/test_sdbes_v7.py; navigator npm ci, npm run test, npm run build. Run on clean disposable checkout; asset building can modify outputs. Existing legacy simulator mismatches are separate from SDBES gates.

No commands were executed in this connector review. Source inventory and documentation are not evidence of new runtime behavior. Audit status: partial; executable baseline, migration adapters, exact V1/V2 semantics coverage, V8 frontend test and full source inspection remain gates. Do not merge a code release until they pass.
