"""Deterministic coupled nonlinear benchmark; run from meta_design with Python 3.10+.
The verifier is exact here, reformulation is scripted, and budget units are abstract.
"""
from math import sin, cos, sqrt
from random import Random
from collections import defaultdict
from policy import Action, Evidence, Proposal, decide
from diagnosis import Diagnosis

BUDGET = 60
DIMS = (8, 32, 128, 256)
CASES = ('correct', 'biased', 'omitted', 'both', 'slow')
STRATEGIES = ('fixed', 'periodic', 'evidence')


def response(x):
    return [v + .25*sin(x[(i+1)%len(x)]) + .15*v*x[i-1]
            for i,v in enumerate(x)]


def rms(v):
    return sqrt(sum(z*z for z in v)/len(v))


def project(x):
    x = [max(-1., min(1., v)) for v in x]
    scale = min(1., sqrt(.5)/max(rms(x), 1e-12))
    return [v*scale for v in x]


def optimize_step(x, residual, active, rate=.45):
    n = len(x)
    grad = [residual[i]*(1+.15*x[i-1]) + .25*cos(x[i])*residual[i-1]
            + .15*x[(i+1)%n]*residual[(i+1)%n] for i in range(n)]
    return project([v-rate*g if a else 0. for v,g,a in zip(x,grad,active)])


def trial(n, seed, case, strategy):
    rng = Random(seed)
    target = response([rng.uniform(-.65,.65) for _ in range(n)])
    proxy = [v + (rng.choice((-1,1))*.35 if case in ('biased','both') else 0)
             for v in target]
    active = [not (case in ('omitted','both') and i%3==0) for i in range(n)]
    x, history, edits, searches, spent = [0.]*n, [], 0, 0, 0
    while True:
        # One response and two residuals per decision, shared by all strategies.
        y = response(x)
        r = [v-t for v,t in zip(y,target)]
        p = [v-t for v,t in zip(y,proxy)]
        error, loss = rms(r), rms(p)
        hard = rms(x)**2 <= .5+1e-12 and max(map(abs,x)) <= 1+1e-12
        ok = error <= .025 and max(map(abs,r)) <= .08
        # Detect stagnant proxy or diverging requirement trend, not the case label.
        history.append((loss,error))
        trigger = False
        if len(history)>=5:
            old_p,old_r = history[-5]
            trigger = (old_p-loss < .004 or (old_p-loss > .015 and old_r-error < .002))
        editable = not edits
        reframe = editable and ((strategy=='periodic' and searches>=8) or
                                (strategy=='evidence' and trigger))
        # Historical heuristic baseline: intentionally supplies scripted diagnosis.
        e = Evidence(ok, True, hard, True, True, True,
                     diagnosis=Diagnosis.FORMULATION if reframe else Diagnosis.UNKNOWN)
        proposals = [Proposal(Action.SEARCH, 3, 1, 'current', True)]
        if reframe:
            proposals.append(Proposal(Action.REFORMULATE, 6, 2, 'current', True))
        d = decide(e, proposals, BUDGET-spent)
        if d.action in (Action.ACCEPT_DIGITAL, Action.UNRESOLVED):
            return d.action==Action.ACCEPT_DIGITAL, spent, edits, error
        if d.action == Action.REFORMULATE:
            # Independent requirements supply the target; all variables can be released.
            proxy, active = target[:], [True]*n
            edits += 1
            spent += 2
            history.clear()
        else:
            x = optimize_step(x,p,active, .015 if case=='slow' else .45)
            searches += 1
            spent += 1


def main():
    rows = defaultdict(list)
    for n in DIMS:
        for case in CASES:
            for strategy in STRATEGIES:
                for seed in range(20):
                    rows[n,case,strategy].append(trial(n,seed,case,strategy))
    print('dimension,case,strategy,success,n,mean_cost,edits,mean_rms')
    for (n,c,s),v in rows.items():
        print(f'{n},{c},{s},{sum(t[0] for t in v)},{len(v)},'
              f'{sum(t[1] for t in v)/len(v):.2f},{sum(t[2] for t in v)},'
              f'{sum(t[3] for t in v)/len(v):.5f}')

if __name__ == '__main__':
    main()
