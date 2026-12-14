import networkx as nx
from resilientim.diffusion.ic import monte_carlo
from resilientim.sampling.rr import sample_global_rr, sample_community_rr, estimate_influence, estimate_coverage

def test_rr_estimators_track_forward_monte_carlo_on_tiny_graph():
    graph = nx.DiGraph()
    graph.add_nodes_from([(0, {"community": "left"}), (1, {"community": "left"}),
                          (2, {"community": "right"}), (3, {"community": "right"})])
    graph.add_edge(0, 1, activation_probability=.4)
    graph.add_edge(1, 2, activation_probability=.3)
    graph.add_edge(3, 2, activation_probability=.5)
    seeds = {0, 3}
    mc = monte_carlo(graph, seeds, 12000, seed=22)
    global_estimate = estimate_influence(seeds, sample_global_rr(graph, 12000, seed=23), 4)
    assert abs(global_estimate - mc["influence"]) < .12
    labels = {n: data["community"] for n, data in graph.nodes(data=True)}
    for i, community in enumerate(("left", "right")):
        rooted = sample_community_rr(graph, labels, community, 12000, seed=30+i)
        assert abs(estimate_coverage(seeds, rooted) - mc["coverage"][community]) < .025
