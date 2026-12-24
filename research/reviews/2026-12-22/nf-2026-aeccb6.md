PAPER: Hard-constrained two-stage cascade regression for real-time optical plasma boundary reconstruction on the EAST tokamak / nf-2026-aeccb6 / Nuclear Fusion (2026) / 2026-12-22
BIND: E-RL
GATES: G1=pass G2=pass G3=pass G4=fail G5=pass G6=pass
MATH: Nuclear Fusion RSS + Crossref. DOI 10.1088/1741-4326/aeccb6. Licence https://creativecommons.org/licenses/by/4.0/.
SCORE: E-RL stays C4
ACTION: HOLD
ROUTE: QUEUE
VERSION: none
DISPUTER: Real-time optical LCFS reconstruction (923-1213 fps) is a strong diagnostic subsystem for Bus A, but does not demonstrate closed-loop RL control or burn control under E-RL (G4 fail, OI-050). E-RL stays C4.
LEDGER: none.
WHY QUEUED: A1 pass (E-RL only). A2 miss (G4 fail: optical boundary reconstruction vs closed-loop RL). A3 miss (HOLD). A4 miss (C unchanged). A5 pass (Nuclear Fusion). A6 pass. A7 miss (new HOLD counted as A7 miss). A8 pass.
AUTO-GATE: miss A2, A3, A4, A7

CORE: Lightweight two-stage cascade (structured MobileNetV2 + 1D geometry network with hard-constrained continuity gap << 1 mm) regresses the EAST X-point (3.49 mm MAE) and 200-point LCFS (3.27 mm radial error, 4.37 mm held-out) directly from visible-light images at 923-1213 fps without magnetic diagnostics.
WHY: Relevant to E-RL (Bus A plant-attach real-time plasma control) as a sub-millisecond optical state-estimation diagnostic, but provides boundary reconstruction rather than closed-loop RL actuation or burn control (G4 fail; OI-050). E-RL stays C4.
LIMIT: Trained and evaluated on EAST visible-light camera frames; does not demonstrate closed-loop RL actuation, burning-plasma neutron-hardened optics, or burn control.
PILLAR: none
BRIDGE: no
SOURCE TIER: journal. Harvest confidence 78 is the harvest gauge only. Not C.
LICENCE: https://creativecommons.org/licenses/by/4.0/
OA: gold
MACHINE-TRANSLATED: no
