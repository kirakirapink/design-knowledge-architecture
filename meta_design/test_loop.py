import unittest
from diagnosis import Diagnosis
from loop import State, Review, run
from policy import Action, Evidence, Proposal

# Synthetic problem: minimize (x-1)^2, but immutable requirement is x >= 2.
# First formulation searches the wrong proxy; second uses the right target.
def verify(s):
    x = int(s.candidate_id)
    return Review(s, Evidence(x >= 2, True, True, True, True, True,
                              proxy_mismatch=s.problem_id == 'p0' and x == 1,
                              diagnosis=Diagnosis.FORMULATION if s.problem_id == 'p0' and x == 1 else Diagnosis.UNKNOWN), ('obs',))

def plan(s, r, remaining):
    if r.evidence.proxy_mismatch:
        return [Proposal(Action.REFORMULATE, 4, 1, 'obs', True)]
    return [Proposal(Action.SEARCH, 3, 1, 'obs', True)]

def execute(s, p):
    if p.action == Action.REFORMULATE:
        return State(s.requirement_id, 'p1', s.candidate_id)
    return State(s.requirement_id, s.problem_id, '1' if s.problem_id == 'p0' else '2')

class LoopTests(unittest.TestCase):
    def setUp(self):
        self.initial = State('r0', 'p0', '0')

    def test_reformulation_then_reverify(self):
        steps = run(self.initial, 3, verify, plan, execute)
        self.assertEqual([s.action for s in steps], [Action.SEARCH, Action.REFORMULATE,
                         Action.SEARCH, Action.ACCEPT_DIGITAL])
        self.assertEqual(steps[-1].state.problem_id, 'p1')
        self.assertEqual(steps[-1].remaining, 0)

    def test_fixed_problem_stalls(self):
        fixed = lambda s, r, b: [Proposal(Action.SEARCH, 3, 1, 'obs', True)]
        steps = run(self.initial, 3, verify, fixed, execute)
        self.assertEqual(steps[-1].action, Action.UNRESOLVED)

    def test_stale_review(self):
        with self.assertRaisesRegex(ValueError, 'unbound'):
            run(self.initial, 3, lambda s: verify(State('r0', 'p0', '1')), plan, execute)

    def test_requirements_immutable(self):
        with self.assertRaisesRegex(ValueError, 'immutable'):
            run(self.initial, 3, verify, plan, lambda s,p: State('changed', 'p0', '1'))

    def test_unauthorized_problem_edit(self):
        with self.assertRaisesRegex(ValueError, 'outside'):
            run(self.initial, 3, verify, plan, lambda s,p: State('r0', 'p1', '1'))

    def test_unbacked_action_rejected(self):
        steps = run(self.initial, 3, verify,
                    lambda s,r,b: [Proposal(Action.SEARCH, 3, 1, 'absent', True)], execute)
        self.assertEqual(steps[-1].action, Action.UNRESOLVED)

    def test_reused_problem_version_rejected(self):
        with self.assertRaisesRegex(ValueError, 'new problem version'):
            run(State('r0','p0','1'), 3, verify, plan, lambda s,p: s)

if __name__ == '__main__':
    unittest.main()
