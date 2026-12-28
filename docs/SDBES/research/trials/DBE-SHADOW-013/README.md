# DBE-SHADOW-013 — width-capped typed-gate bounds and exact Taylor jets

2026-12-20; parent 012. 12 synthetic V3 threshold-gate graphs; 6 development and 6 predeclared holdout seeds; 180/180 bound and coverage checks, 12/12 native optimum matches, 10,440 coverage incidences. W=16 score ranking closes 5/6 heldout intervals; summed gap 17 vs 158 at W=1. Restricted-as-upper fails 105/180; relaxed-as-feasible fails 157/180. Width cap is not memory cap; abstract coverage does not enumerate ties. No real typed production graph or persistent native solver.

MLE-004: three synthetic gate-derived polynomials from seed 2300; exact rational jets vs SymPy and torch.func.jacfwd. 96/96 coefficients match exact oracle; max native error 3.56e-15; 3/3 unit inverse and nonunit rejection checks. Higher terms omitted, zero divisors, no division algebra, no novelty or promotion. Primary process CPU 1.92s; MLE 20.99s, imports included. No speed claim. Prior 012 four execution hashes verified; 002/003 originals missing.

[Manifest](manifest-summary.json) · [Exact execution archive](artifacts.tar.xz). Unpack and run commands from manifest.
