# G4-E-QEC 1.0

This version interprets the Observatory platform gate G4 for the E-QEC claim, “Surface-code / qLDPC is the error layer.” It records whether the **focal result** studies that layer and separately whether it supplies physical evidence for the claim's distance-scaling test. Apply it prospectively to a dated review. Record the version, focal arm, comparator, source locator and the four fields below.

## 1. Platform applicability (`g4`)

- `match` requires **both** an eligible code and an error-layer operation on that code. Eligible families are surface codes (including rotated surface codes) and quantum LDPC families. For the latter, accept an explicitly identified qLDPC construction or a documented family with bounded-weight checks and bounded checks per qubit as block length grows. A standard local 2D triangular color-code family on a fixed-valence, bounded-face tiling satisfies this test. The words “color code,” a single small stabilizer table or low density of one finite matrix alone leave membership open.
- Eligible operations include repeated syndrome extraction, decoding, logical-memory storage, protected preparation or logical operations when the paper analyzes or exercises their error-correction/detection mechanism. A decoder running on classical hardware can match if the connection to an eligible code and operation is explicit. A surface-code citation, an unused comparator, an unencoded processor calculation or a bare physical component does not establish that connection.
- Use `no_match` when the focal code or operation is demonstrably outside this scope. Use `undetermined` when a necessary fact is missing. If a source has several arms, assess them separately. Attribute a family, hardware run and endpoint only to the arm that produced them. When the packet names an arm, score exactly that arm.

G4 applies to a theoretical construction, simulation or device result on the same terms. In a binary legacy gate only `match` can count as pass. Record the distinction between `no_match` and `undetermined` in the rationale. An undetermined case requires a source clarification.

## 2. Origin of the focal evidence (`evidence`)

Use `quantum_device` for an observation measured on physical qubits, including offline analysis of actual device shots if the measured outcome is attributable to those shots. Use `classical_device` for a measured classical implementation such as FPGA decoder latency, `simulation` for numerical samples or synthetic circuit noise, `analysis` for a proof, design or analytic estimate, and `unspecified` if the origin is missing. Follow the origin of the **focal result**. Device-calibrated noise in a simulation remains simulation. If measurements and simulation are inseparable in the supplied description, record `unspecified` and state what would resolve it.

## 3. Quantity reported (`endpoint`)

Use `memory` for a repeated-QEC logical-memory failure probability or rate per round, cycle or unit time, or a logical-memory lifetime. A fitted decay rate or a per-cycle failure rate can qualify. Use `other` for a specified alternative such as state-preparation fidelity, gate error, application performance, a threshold alone, classical throughput or logical error per gate. Use `unspecified` when the focal quantity is absent or ambiguous. A rate at a single distance can be a memory endpoint. Keep units, postselection and exposure explicit in the rationale.

## 4. Hardware distance-scaling evidence (`hardware_scaling`)

Use `yes` only when the focal result satisfies **all** of the following.

1. G4 is `match` and the evidence is `quantum_device`.
2. A `memory` endpoint is measured at two or more stated code distances (or documented sizes with a justified ordering in distance) on comparable hardware and operating conditions. A numerical ratio or suppression factor between stated distances can carry the comparison.
3. The metric and exposure are meaningfully comparable. Conditioning or postselection is consistent and disclosed if used. Record any conditional inference as such. A single-distance device result paired with simulated larger codes cannot supply this comparison.

Record `no` if any input rules it out. Record `unresolved` if it remains plausible but the evidence supplied omits a required fact. State the blocker. Improvement, deterioration and a null comparison can all qualify as observations. Record the direction and uncertainty independently. A `yes` makes the result eligible for examination of this particular hardware question. Any strength or grade change still needs the existing G1–G6, A1–A8, venue/replication and scoped review requirements as applicable. A logical-memory comparison supplies no direct measurement of generic plant performance or a different device.

Each review produces `id`, `g4`, `evidence`, `endpoint`, `hardware_scaling` and a brief `reason`. Never infer a new historical decision or a confidence grade from these fields alone.
