"""One objective only: average final exact-match reconstruction accuracy."""

from core.simulation import Simulation


class FitnessEvaluator:
    """Evaluate candidate graphs on a search-only bank of independently reset tasks."""

    def __init__(self, scenarios, config, mode="deterministic", llm=None):
        if not scenarios:
            raise ValueError("Fitness needs at least one search scenario")
        self.scenarios = tuple(scenarios)
        self.config, self.mode, self.llm = config, mode, llm
        self.evaluations: list[dict] = []

    def evaluate(self, network) -> float:
        results = [Simulation(network, scenario, self.config, self.mode, self.llm).run()
                   for scenario in self.scenarios]
        # Exact integer tally avoids floating-point tie breaks between equal reconstructions.
        fitness = sum(result["correct_fields"] for result in results) / sum(
            result["scored_fields"] for result in results)
        assert 0.0 <= fitness <= 1.0
        self.evaluations.append({"evaluation_id": len(self.evaluations), "fitness": fitness,
                                 "edges": network.get_edges(), "results": results})
        return fitness
