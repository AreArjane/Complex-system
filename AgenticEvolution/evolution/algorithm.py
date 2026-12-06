"""Manual rank selection, inheritance, one-edge mutation and one-copy elitism."""

import numpy as np
from core.network import AgentNetwork
from evolution.individual import Individual


class EvolutionaryAlgorithm:
    """Search a fixed-resource topology landscape without inspecting held-out tasks."""

    def __init__(self, config, evaluator, seed: int):
        self.config, self.evaluator = config, evaluator
        self.rng = np.random.default_rng(seed)
        self.population: list[Individual] = []
        self.history: list[dict] = []
        self.candidate_evaluations = 0

    def initialize_population(self):
        ring = AgentNetwork()
        self.population = [Individual(ring.get_edges())]
        seen = {ring.get_edges()}
        # Each candidate starts independently from the ring and receives 1-9 random one-edge rewires.
        attempts = 0
        while len(self.population) < self.config.population_size:
            candidate = ring.copy()
            for _ in range(int(self.rng.integers(1, 10))):
                candidate = candidate.rewire(self.rng)
            attempts += 1
            if candidate.get_edges() not in seen:
                self.population.append(Individual(candidate.get_edges()))
                seen.add(candidate.get_edges())
            if attempts > 10000:
                raise ValueError("Cannot construct this many distinct initial topologies")
        self.history = []
        self.candidate_evaluations = 0

    def evaluate_population(self):
        for individual in self.population:
            if individual.fitness is None:
                individual.fitness = self.evaluator.evaluate(individual.network())
                individual.evaluation_id = len(self.evaluator.evaluations) - 1
                self.candidate_evaluations += 1

    def selection_probabilities(self) -> np.ndarray:
        """Ranks 1..P, with average ranks for ties; no candidate has zero weight."""
        values = np.asarray([individual.fitness for individual in self.population], dtype=float)
        if not np.isfinite(values).all():
            raise ValueError("Evaluate population before selection")
        ranks = np.asarray([1 + np.sum(values < value) + (np.sum(values == value) - 1) / 2
                            for value in values])
        return ranks / ranks.sum()

    def select_parent(self) -> Individual:
        index = int(self.rng.choice(len(self.population), p=self.selection_probabilities()))
        return self.population[index]

    def mutate(self, parent: Individual) -> Individual:
        child_network = parent.network().rewire(self.rng)
        return Individual(child_network.get_edges())

    def next_generation(self):
        elite = max(self.population, key=lambda individual: individual.fitness).clone()
        offspring = [self.mutate(self.select_parent())
                     for _ in range(self.config.population_size - self.config.elite_size)]
        self.population = [elite, *offspring]

    def _record(self, generation: int):
        fitness = [individual.fitness for individual in self.population]
        self.history.append({"generation": generation, "population_fitness": fitness,
                             "best_fitness": max(fitness), "average_fitness": float(np.mean(fitness)),
                             "diversity": len({individual.genotype for individual in self.population}) / len(self.population),
                             "candidate_evaluations": self.candidate_evaluations,
                             "population": [{"edges": individual.genotype, "fitness": individual.fitness,
                                             "evaluation_id": individual.evaluation_id}
                                            for individual in self.population]})

    def run(self) -> Individual:
        self.initialize_population()
        for generation in range(self.config.generations):
            self.evaluate_population()
            self._record(generation)
            if generation + 1 < self.config.generations:
                self.next_generation()
        return max(self.population, key=lambda individual: individual.fitness).clone()
