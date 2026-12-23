"""Exact identifiability example for two candidate mechanisms.

H0: y = x. H1: y = x XOR a. Passive observations always use a=0.
An intervention sets a=1 and reveals which mechanism generated the response.
"""
from fractions import Fraction
from itertools import product
import json


def outcome(mechanism, x, a):
    return x if mechanism == 0 else x ^ a


def main():
    passive = [(x, 0) for x in (0, 1)]
    active = [(x, 1) for x in (0, 1)]
    passive_equal = all(outcome(0, *q) == outcome(1, *q) for q in passive)
    active_separates = all(outcome(0, *q) != outcome(1, *q) for q in active)
    # Prior 1/2 per mechanism, noise free. Without intervention all posteriors stay 1/2.
    passive_error = Fraction(1, 2)
    intervention_error = Fraction(0)
    assert passive_equal and active_separates
    print(json.dumps(dict(passive_queries=passive, interventions=active,
                          passive_indistinguishable=passive_equal,
                          every_intervention_separates=active_separates,
                          passive_best_error=str(passive_error),
                          intervention_best_error=str(intervention_error))))


if __name__ == '__main__':
    main()
