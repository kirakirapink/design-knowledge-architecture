"""Conservative diagnosis from repeated, paired, feasible counterfactual probes."""
from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import mean, stdev
from enum import Enum

class Diagnosis(str, Enum):
    UNKNOWN = 'unknown'
    SOLVER = 'solver'
    FORMULATION = 'formulation'

@dataclass(frozen=True)
class Probe:
    # Positive gains are reductions in independently measured requirement loss.
    restricted: float
    expanded: float
    proxy_conflict: float


def lower(values, noise_floor):
    return mean(values) - 3 * max(stdev(values)/sqrt(len(values)), noise_floor)


def diagnose(probes, *, noise_floor, tolerance=.005):
    """Heuristic evidence threshold, not a calibrated statistical guarantee.

    Expanded probe must differ only by an authorized formulation change;
    both probes must use comparable solver effort and feasible candidates.
    proxy_conflict must be measured in comparable units independently.
    """
    if not isfinite(noise_floor) or noise_floor < 0 or not isfinite(tolerance) or tolerance <= 0:
        raise ValueError('invalid uncertainty or tolerance')
    if len(probes) < 5 or not all(isfinite(v) for p in probes for v in
                                  (p.restricted, p.expanded, p.proxy_conflict)):
        return Diagnosis.UNKNOWN
    restricted = lower([p.restricted for p in probes], noise_floor)
    advantage = lower([p.expanded-p.restricted for p in probes], 2*noise_floor)
    expanded = lower([p.expanded for p in probes], noise_floor)
    conflict = lower([p.proxy_conflict for p in probes], noise_floor)
    # Repair the current solver first if it demonstrably improves the requirement.
    if restricted > tolerance:
        return Diagnosis.SOLVER
    if expanded > tolerance and (advantage > tolerance or conflict > tolerance):
        return Diagnosis.FORMULATION
    return Diagnosis.UNKNOWN
