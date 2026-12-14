import networkx as nx
from resilientim.diffusion.ic import ic_diffusion, monte_carlo
from resilientim.sampling.rr import rr_set, sample_global_rr, estimate_influence

def test_ic_deterministic_edges_and_orientation():
    g = nx.DiGraph(); g.add_edge('a','b',activation_probability=1); g.add_edge('b','c',activation_probability=0)
    assert ic_diffusion(g, ['a'], seed=1) == {'a','b'}
    assert ic_diffusion(g, ['c'], seed=1) == {'c'}

def test_mc_counts_community_coverage():
    g = nx.DiGraph(); g.add_nodes_from([(0, {'community': 0}), (1, {'community': 1})])
    g.add_edge(0,1,activation_probability=1)
    result = monte_carlo(g, [0], 3, seed=2)
    assert result['influence'] == 2
    assert result['coverage'] == {0: 1.0, 1: 1.0}

def test_global_rr_and_estimator_seed_cover_all_nodes_at_p_one():
    g = nx.DiGraph(); g.add_edges_from([(0,1,{'activation_probability':1}), (1,2,{'activation_probability':1})])
    assert rr_set(g, 2, rng=__import__('random').Random(2)) == frozenset({0,1,2})
    rr = sample_global_rr(g, 100, seed=5)
    assert estimate_influence([0], rr, 3) == 3
