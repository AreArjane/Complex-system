"""The communication environment; evolution changes only its edge arrangement."""

from itertools import combinations
import networkx as nx
import numpy as np


class AgentNetwork:
    """Connected simple six-node, six-edge graph with copy-safe rewiring."""

    def __init__(self, edges=None):
        self.graph = nx.Graph()
        self.initialize(edges)

    def initialize(self, edges=None):
        self.graph.clear()
        self.graph.add_nodes_from(range(6))
        # Baseline (fixed ring): with no edge list, connect 0–1–2–3–4–5–0.
        # Evolved: an explicit edge list comes from a search candidate or a selected graph.
        supplied = list(edges) if edges is not None else [(i, (i + 1) % 6) for i in range(6)]
        canonical = [tuple(sorted(edge)) for edge in supplied]
        if len(canonical) != len(set(canonical)):
            raise ValueError("Duplicate edges are not allowed")
        self.graph.add_edges_from(canonical)
        self.node_order = tuple(range(6))
        # Curriculum: Lecture 5 covers adjacency matrices and graph neighbourhoods.
        # External: NetworkX builds the binary array with an explicit node order.
        self.adjacency_matrix = nx.to_numpy_array(self.graph, nodelist=self.node_order,
                                                 dtype=np.int64, weight=None)
        self.adjacency_matrix.setflags(write=False)
        self.validate()

    def validate(self) -> bool:
        if (set(self.graph.nodes) != set(range(6)) or self.graph.number_of_edges() != 6
                or nx.number_of_selfloops(self.graph) or not nx.is_connected(self.graph)):
            raise ValueError("Network must be simple, connected, with six nodes and six edges")
        if not np.array_equal(self.adjacency_matrix, nx.to_numpy_array(
                self.graph, nodelist=self.node_order, dtype=np.int64, weight=None)):
            raise ValueError("Stored adjacency matrix does not match the communication graph")
        return True

    def get_neighbors(self, agent_id: int) -> list[int]:
        if agent_id not in self.graph:
            raise nx.NetworkXError(f"Agent {agent_id} is not in the communication graph")
        return np.flatnonzero(self.adjacency_matrix[agent_id]).tolist()

    def reachability(self, rounds: int) -> np.ndarray:
        """Ordered node pairs reachable in at most t hops, including each node itself."""
        # Curriculum: Lectures 2 and 5 connect synchronous propagation to paths on a graph.
        # External: This project uses Boolean matrix propagation with I + A to count pairs
        # within a fixed number of rounds. The identity keeps already reachable pairs.
        if rounds < 0:
            raise ValueError("Reachability rounds must be nonnegative")
        reachable = np.eye(len(self.node_order), dtype=bool)
        one_step = self.adjacency_matrix + np.eye(len(self.node_order), dtype=np.int64)
        for _ in range(rounds):
            # Threshold each step: counts stay bounded, even for a long horizon.
            reachable = (reachable.astype(np.int64) @ one_step) > 0
        return reachable

    def get_edges(self) -> tuple[tuple[int, int], ...]:
        return tuple(sorted(tuple(sorted(edge)) for edge in self.graph.edges))

    def copy(self):
        return AgentNetwork(self.get_edges())

    def rewire(self, rng: np.random.Generator | None = None):
        """Rejection sampling of one removed edge and one formerly absent edge."""
        # Curriculum: Lectures 5 and 7 cover changes to network links and mutation.
        rng = rng if rng is not None else np.random.default_rng()
        edges = self.get_edges()
        absent = sorted(set(combinations(range(6), 2)) - set(edges))
        # External: Shuffle the finite set of edge replacements and accept the first
        # connected graph. This project uses this rule to preserve six edges and connectivity.
        proposals = [(removed, added) for removed in edges for added in absent]
        for index in rng.permutation(len(proposals)):
            removed, added = proposals[int(index)]
            candidate = self.graph.copy()
            candidate.remove_edge(*removed)
            candidate.add_edge(*added)
            if nx.is_connected(candidate):
                return AgentNetwork(candidate.edges)
        raise RuntimeError("No valid rewiring exists")

    def measurements(self) -> dict:
        # Curriculum: Lecture 5 covers density, degree, paths, clustering and centrality.
        # External: NetworkX provides the implementations used for these measures.
        graph = self.graph
        return {"nodes": len(graph), "edges": graph.number_of_edges(),
                "node_order": list(self.node_order), "adjacency_matrix": self.adjacency_matrix.tolist(),
                "density": nx.density(graph), "average_degree": sum(dict(graph.degree()).values()) / len(graph),
                "degree_distribution": dict(graph.degree()),
                "characteristic_path_length": nx.average_shortest_path_length(graph),
                "diameter": nx.diameter(graph), "clustering": nx.average_clustering(graph),
                "degree_centrality": nx.degree_centrality(graph),
                "betweenness_centrality": nx.betweenness_centrality(graph)}
