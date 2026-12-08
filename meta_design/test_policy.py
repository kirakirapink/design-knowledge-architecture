import unittest
from diagnosis import Diagnosis
from policy import Action, Evidence, Proposal, decide, improvement_ratio

class PolicyTests(unittest.TestCase):
    def evidence(self, **kw):
        defaults = dict(requirements_pass=False, mandatory_evidence_complete=True,
                        hard_constraints_pass=True, version_matches=True,
                        solver_ok=True, model_applicable=True)
        return Evidence(**(defaults | kw))

    def p(self, action, gain=5, cost=1, authorized=True):
        return Proposal(action, gain, cost, "observation-1", authorized)

    def test_accept(self):
        self.assertEqual(decide(self.evidence(requirements_pass=True), [], 0).action,
                         Action.ACCEPT_DIGITAL)

    def test_unknown_never_passes(self):
        for field in ("mandatory_evidence_complete", "hard_constraints_pass",
                      "version_matches", "solver_ok", "model_applicable"):
            with self.subTest(field=field):
                self.assertEqual(decide(self.evidence(requirements_pass=True, **{field:False}),
                                        [], 1).action, Action.UNRESOLVED)

    def test_reframe_when_value_higher(self):
        self.assertEqual(decide(self.evidence(proxy_mismatch=True, diagnosis=Diagnosis.FORMULATION),
            [self.p(Action.SEARCH, 2), self.p(Action.REFORMULATE, 5)], 2).action,
            Action.REFORMULATE)

    def test_solver_failure_not_reframe(self):
        self.assertEqual(decide(self.evidence(solver_ok=False),
            [self.p(Action.REFORMULATE, 100), self.p(Action.DIAGNOSE_SOLVER)], 2).action,
            Action.DIAGNOSE_SOLVER)

    def test_budget_and_permission(self):
        self.assertEqual(decide(self.evidence(),
            [self.p(Action.SEARCH, 10, 5), self.p(Action.REFORMULATE, authorized=False)], 2).action,
            Action.UNRESOLVED)

    def test_no_value_not_converged(self):
        self.assertEqual(decide(self.evidence(), [self.p(Action.SEARCH, 1, 1)], 2).action,
                         Action.UNRESOLVED)

    def test_stale_evidence_requires_observation(self):
        self.assertEqual(decide(self.evidence(version_matches=False),
            [self.p(Action.REFORMULATE, 100), self.p(Action.OBSERVE)], 2).action, Action.OBSERVE)

    def test_ratio(self):
        self.assertIsNone(improvement_ratio(1, 0))
        self.assertAlmostEqual(improvement_ratio(2, 4), .5)

    def test_proxy_conflict_blocks_accept(self):
        self.assertEqual(decide(self.evidence(requirements_pass=True, proxy_mismatch=True),
                                [], 0).action, Action.UNRESOLVED)

    def test_reject_nonfinite_values(self):
        self.assertEqual(decide(self.evidence(),
            [self.p(Action.SEARCH, float("inf"))], 2).action, Action.UNRESOLVED)

if __name__ == "__main__":
    unittest.main()
