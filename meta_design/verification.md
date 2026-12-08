# Initial verification report (2026-12-08)

## Executed tests
Python standard-library unittest, executed in a local sandbox using source files whose Git blob hashes match the branch:
- policy.py: 931e41d9a383793957c87f1e99b8970c55d1c49a
- test_policy.py: abcf5f9cc7c8b435451040e64535fcbf8b98ed82
- loop.py: a5dec1279454e4c31382a4adf7e224342c0d04a9
- test_loop.py: 101c5d2dff7830ba7a9fa8f43b70faf38eadb481

17 tests passed (10 policy, 7 orchestration). Reproduce: python -m unittest discover -s meta_design -v.

Synthetic example: fixed surrogate optimum x=1 conflicts with immutable requirement x>=2. Under a toy budget of 3, fixed formulation stops unresolved; the scripted alternative searches, reformulates, searches again, and passes independent digital verification. This is a control-flow test, not an empirical demonstration of autonomous problem discovery or superior optimization. The planner and executor are scripted, and the cost ledger uses estimated costs.

## Research verification and next steps
- Hay et al. (2012), Selecting Computations: Theory and Applications: https://proceedings.mlr.press/r10/hay12a.html — metalevel Bayesian decisions, not a universal reframe criterion.
- Dorst & Cross (2001): https://doi.org/10.1016/S0142-694X(01)00009-6 — descriptive co-evolution of problem and solution spaces, not a numerical switching rule.
- Alexandrov et al. (1998): https://doi.org/10.1007/BF01197433 — approximation management with trust regions under stated mathematical assumptions.

The current controller ranks externally estimated action gains; it does not estimate them itself. Do not interpret this as implementing the full theoretical methods. Full literature review, independent evidence storage, calibrated value estimates, multi-step planning, actual cost measurement and real solver validation remain open. The orchestrator uses injectable interfaces but not actual independent LLM processes. Its ID/authorization checks are prototype contracts, not a security boundary. No physical or production sign-off is implied.

Next: benchmark with hidden failure causes (wrong surrogate, variable omission, inaccurate model, solver fault, budget insufficiency), compare fixed search / periodic reframing / evidence-based reframing with equal cost, and report false reframing, missed reframing, goal achievement, total cost and unresolved rate. Then connect real model and solver adapters without exposing proprietary inputs in this public repository.
