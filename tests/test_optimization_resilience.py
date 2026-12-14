import networkx as nx
from resilientim.objectives.welfare import welfare
from resilientim.optimization.greedy import greedy_cover
from resilientim.optimization.pareto import Candidate, dominates, pareto_update
from resilientim.resilience.r_feas import classify, assess_candidate

def test_welfare_monotone_and_formula():
    assert abs(welfare({'a': .5}, {'a': 1}, .5) - __import__('math').log(2)) < 1e-12
    assert welfare({'a': .8}, eta=.1) > welfare({'a': .2}, eta=.1)

def test_pareto_and_greedy_cover():
    a, b = Candidate(frozenset({1}), 3, 2), Candidate(frozenset({2}), 2, 1)
    assert dominates(a,b) and len(pareto_update([a], b)) == 1
    assert greedy_cover([1,2], 2, lambda s: len(s), 1) == {1}

def test_rfeas_certificates_and_uncertain_cap():
    status, lo, hi = classify({'a': .9}, {'a': .05}, {'a': 1}, .1, 1)
    assert status == 'CERTIFIED_FEASIBLE' and lo <= hi
    g = nx.DiGraph(); g.add_node(0)
    result = assess_candidate(g, {0}, {0:'a'}, 2, initial_samples=2, max_samples=2, seed=4)
    assert result['decision'] == 'UNCERTAIN_INSUFFICIENT_EVIDENCE'
