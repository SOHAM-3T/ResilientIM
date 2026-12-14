import networkx as nx
import pytest
from resilientim.graph import (assign_probabilities, load_edge_list, make_synthetic_graph,
                               preprocess_graph, validate_partition)

def test_unequal_synthetic_sizes_and_partition():
    g = make_synthetic_graph(3, 1, 0, 0, 3, community_sizes=[1, 3, 2])
    assert [sum(d['community'] == c for _, d in g.nodes(data=True)) for c in range(3)] == [1, 3, 2]
    assert len(validate_partition(g)) == 6

def test_edge_list_weights_are_not_activation_probabilities(tmp_path):
    path = tmp_path / 'edges.txt'; path.write_text('a b 0.7\na b 0.2\na a 1\n')
    graph = load_edge_list(path, directed=True, weight_column=2)
    assert graph['a']['b']['raw_weight'] == .2
    assert 'activation_probability' not in graph['a']['b']
    clean = preprocess_graph(graph, directed=True)
    assert not clean.has_edge('a', 'a')

def test_probability_rules_and_partition_reject_missing_nodes():
    graph = nx.DiGraph(); graph.add_edge(0, 1, weight=.4)
    with pytest.raises(ValueError): assign_probabilities(graph, 'weight', weight_attribute='missing')
    assign_probabilities(graph, 'weight', weight_attribute='weight')
    assert graph[0][1]['activation_probability'] == .4
    with pytest.raises(ValueError): validate_partition(graph, {0: 'x'})
