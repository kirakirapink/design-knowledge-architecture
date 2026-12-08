"""Bounded meta-design controller. Values are estimates, not a convergence proof."""
from dataclasses import dataclass
from enum import Enum
from math import isfinite
from diagnosis import Diagnosis

class Action(str, Enum):
    SEARCH = "search"
    DIAGNOSE_SOLVER = "diagnose_solver"
    DIAGNOSE_MODEL = "diagnose_model"
    REFORMULATE = "reformulate"
    OBSERVE = "observe"
    ACCEPT_DIGITAL = "accept_digital"
    UNRESOLVED = "unresolved"

@dataclass(frozen=True)
class Evidence:
    requirements_pass: bool
    mandatory_evidence_complete: bool
    hard_constraints_pass: bool
    version_matches: bool
    solver_ok: bool
    model_applicable: bool
    proxy_mismatch: bool = False
    diagnosis: Diagnosis = Diagnosis.UNKNOWN

@dataclass(frozen=True)
class Proposal:
    action: Action
    expected_gain: float
    cost: float
    evidence_id: str
    authorized: bool = False

@dataclass(frozen=True)
class Decision:
    action: Action
    reason: str

def decide(e: Evidence, proposals: list[Proposal], remaining: float) -> Decision:
    if not isfinite(remaining) or remaining < 0:
        raise ValueError("invalid remaining budget")
    if all((e.requirements_pass, e.mandatory_evidence_complete,
            e.hard_constraints_pass, e.version_matches, e.solver_ok,
            e.model_applicable)) and not e.proxy_mismatch:
        return Decision(Action.ACCEPT_DIGITAL, "independent digital evidence passed")
    if remaining == 0:
        return Decision(Action.UNRESOLVED, "budget exhausted; not convergence")
    if not e.solver_ok:
        allowed = {Action.DIAGNOSE_SOLVER, Action.OBSERVE}
    elif not e.version_matches:
        allowed = {Action.OBSERVE}
    elif not e.model_applicable:
        allowed = {Action.DIAGNOSE_MODEL, Action.OBSERVE, Action.REFORMULATE}
    else:
        allowed = {Action.SEARCH, Action.DIAGNOSE_MODEL, Action.REFORMULATE,
                   Action.OBSERVE, Action.DIAGNOSE_SOLVER}
    if e.diagnosis != Diagnosis.FORMULATION:
        allowed.discard(Action.REFORMULATE)
    valid = [p for p in proposals if p.authorized and p.action in allowed
             and p.evidence_id.strip() and isfinite(p.expected_gain)
             and isfinite(p.cost) and 0 < p.cost <= remaining
             and p.expected_gain > p.cost]
    if not valid:
        return Decision(Action.UNRESOLVED, "no authorized positive-value action; not convergence")
    best = max(valid, key=lambda p: (p.expected_gain - p.cost, -p.cost, p.action.value))
    return Decision(best.action, f"estimated net value; evidence={best.evidence_id}")

def improvement_ratio(actual: float, predicted: float, epsilon: float = 1e-12):
    if not all(map(isfinite, (actual, predicted, epsilon))) or epsilon <= 0:
        raise ValueError("invalid ratio input")
    return actual / predicted if predicted > epsilon else None
