"""Minimal agent orchestration; no LLM or physical solver dependency."""
from dataclasses import dataclass
from typing import Protocol
from policy import Action, Evidence, Proposal, decide

@dataclass(frozen=True)
class State:
    requirement_id: str
    problem_id: str
    candidate_id: str

@dataclass(frozen=True)
class Review:
    state: State
    evidence: Evidence
    evidence_ids: tuple[str, ...]

@dataclass(frozen=True)
class Step:
    state: State
    review: Review
    action: Action
    remaining: float
    reason: str

class Verifier(Protocol):
    def __call__(self, state: State) -> Review: ...

class Planner(Protocol):
    def __call__(self, state: State, review: Review, remaining: float) -> list[Proposal]: ...

class Executor(Protocol):
    def __call__(self, state: State, proposal: Proposal) -> State: ...

def run(initial: State, budget: float, verify: Verifier, plan: Planner,
        execute: Executor, max_steps: int = 100) -> list[Step]:
    """Toy cost ledger: reserve estimated cost; real adapters need measured costs.

    Verifier, planner, executor are injectable trust boundaries, not a security sandbox.
    Every decision is preceded by fresh verification; an exception fails closed.
    """
    from math import isfinite
    if not isfinite(budget) or budget < 0 or max_steps < 1:
        raise ValueError("invalid bounds")
    state, remaining, history = initial, budget, []
    seen = {initial.problem_id}
    for _ in range(max_steps):
        review = verify(state)
        if review.state != state or not review.evidence_ids:
            raise ValueError("unbound verification evidence")
        proposals = plan(state, review, remaining)
        # Only actions backed by a current observation enter the gate.
        proposals = [p for p in proposals if p.evidence_id in review.evidence_ids]
        decision = decide(review.evidence, proposals, remaining)
        if decision.action in (Action.ACCEPT_DIGITAL, Action.UNRESOLVED):
            history.append(Step(state, review, decision.action, remaining, decision.reason))
            return history
        # Match the policy ranking, including identical-action proposals.
        eligible = [p for p in proposals if p.action == decision.action and p.authorized
                    and isfinite(p.cost) and isfinite(p.expected_gain)
                    and 0 < p.cost <= remaining and p.expected_gain > p.cost]
        chosen = max(eligible, key=lambda p: (p.expected_gain - p.cost, -p.cost))
        remaining -= chosen.cost
        new = execute(state, chosen)
        if new.requirement_id != initial.requirement_id:
            raise ValueError("immutable requirements changed")
        if chosen.action == Action.REFORMULATE:
            if new.problem_id in seen:
                raise ValueError("reformulation must create a new problem version")
            seen.add(new.problem_id)
        elif new.problem_id != state.problem_id:
            raise ValueError("problem changed outside reformulation")
        history.append(Step(state, review, chosen.action, remaining, decision.reason))
        state = new
    review = verify(state)
    if review.state != state or not review.evidence_ids:
        raise ValueError("unbound verification evidence")
    decision = decide(review.evidence, [], remaining)
    history.append(Step(state, review, decision.action, remaining, "step limit; " + decision.reason))
    return history
