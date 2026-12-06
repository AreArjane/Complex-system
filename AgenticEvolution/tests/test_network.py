import unittest
import numpy as np
from core.network import AgentNetwork


class NetworkTests(unittest.TestCase):
    def test_ring_invariants_and_measurements(self):
        network = AgentNetwork()
        metrics = network.measurements()
        self.assertEqual((metrics["nodes"], metrics["edges"]), (6, 6))
        self.assertAlmostEqual(metrics["density"], 0.4)
        self.assertEqual(metrics["diameter"], 3)
        self.assertAlmostEqual(metrics["characteristic_path_length"], 1.8)
        self.assertTrue(all(len(network.get_neighbors(i)) == 2 for i in range(6)))

    def test_stored_adjacency_matrix_matches_edges_and_neighborhoods(self):
        network = AgentNetwork()
        matrix = network.adjacency_matrix
        self.assertIsInstance(matrix, np.ndarray)
        self.assertEqual(matrix.shape, (6, 6))
        np.testing.assert_array_equal(matrix, matrix.T)
        np.testing.assert_array_equal(matrix.diagonal(), np.zeros(6))
        self.assertEqual(int(matrix.sum()), 12)
        for agent in range(6):
            self.assertEqual(network.get_neighbors(agent), np.flatnonzero(matrix[agent]).tolist())
        self.assertEqual(network.measurements()["adjacency_matrix"], matrix.tolist())
        self.assertEqual(network.measurements()["node_order"], list(range(6)))
        with self.assertRaises(ValueError):
            matrix[0, 1] = 0

    def test_matrix_reachability_counts_include_self_and_match_ring_distances(self):
        network = AgentNetwork()
        self.assertEqual([int(network.reachability(t).sum()) for t in range(4)], [6, 18, 30, 36])
        np.testing.assert_array_equal(network.reachability(0), np.eye(6, dtype=bool))
        known_shortcut_graph = AgentNetwork([(0, 1), (0, 3), (1, 2), (1, 5), (3, 4), (4, 5)])
        self.assertEqual(int(known_shortcut_graph.reachability(2).sum()), 32)
        with self.assertRaises(ValueError):
            network.reachability(-1)

    def test_reinitialization_updates_matrix_and_manual_graph_drift_is_rejected(self):
        network = AgentNetwork()
        alternative = network.rewire(np.random.default_rng(42))
        network.initialize(alternative.get_edges())
        np.testing.assert_array_equal(network.adjacency_matrix, alternative.adjacency_matrix)
        ring = AgentNetwork()
        ring.graph.remove_edge(0, 1)
        ring.graph.add_edge(0, 2)
        with self.assertRaisesRegex(ValueError, "adjacency matrix"):
            ring.validate()

    def test_mutation_preserves_constraints_and_parent(self):
        parent = AgentNetwork()
        original = parent.get_edges()
        original_matrix = parent.adjacency_matrix.copy()
        rng = np.random.default_rng(42)
        for _ in range(200):
            child = parent.rewire(rng)
            self.assertTrue(child.validate())
            self.assertNotEqual(child.get_edges(), parent.get_edges())
            self.assertEqual(parent.get_edges(), original)
            self.assertEqual(len(set(child.get_edges()) - set(original)), 1)
            self.assertEqual(len(set(original) - set(child.get_edges())), 1)
            np.testing.assert_array_equal(parent.adjacency_matrix, original_matrix)
            self.assertEqual(np.count_nonzero(child.adjacency_matrix != original_matrix), 4)
            self.assertFalse(np.shares_memory(parent.adjacency_matrix, child.adjacency_matrix))

    def test_invalid_graphs_are_rejected(self):
        edges = list(AgentNetwork().get_edges())
        for invalid in [edges[:-1], edges + [edges[0]], edges[:-1] + [(0, 0)],
                        [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3)]]:
            with self.subTest(edges=invalid), self.assertRaises(ValueError):
                AgentNetwork(invalid)
