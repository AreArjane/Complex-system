"""A network, rather than an LLM agent, is the evolutionary individual."""

from dataclasses import dataclass
from core.network import AgentNetwork


@dataclass
class Individual:
    """Canonical edge-list genotype, reconstructed as the communication phenotype."""

    # Curriculum: Lecture 7 distinguishes the inherited genotype from its phenotype.

    genotype: tuple[tuple[int, int], ...]
    fitness: float | None = None
    evaluation_id: int | None = None

    def __post_init__(self):
        self.genotype = AgentNetwork(self.genotype).get_edges()

    def network(self) -> AgentNetwork:
        return AgentNetwork(self.genotype)

    def clone(self):
        return Individual(self.genotype, self.fitness, self.evaluation_id)
