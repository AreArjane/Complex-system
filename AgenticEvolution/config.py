"""Central experimental controls; topology is the only condition-level change."""

from dataclasses import asdict, dataclass, replace
import os


@dataclass(frozen=True)
class Config:
    """Immutable controls shared by both experimental conditions."""

    num_agents: int = 6
    num_edges: int = 6
    simulation_rounds: int = 2
    population_size: int = 4
    generations: int = 4
    elite_size: int = 1
    fitness_scenarios: int = 2
    evolution_runs: int = 3
    test_scenarios: int = 30
    random_seed: int = 42
    temperature: float = 0.2
    model: str = os.environ.get("OLLAMA_MODEL", "qwen2.5:1.5b")
    ollama_url: str = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
    context_limit: int = 4096
    output_token_limit: int = 256
    message_size_limit: int = 512  # UTF-8 bytes per directed transmission
    field_size_limit: int = 64
    memory_limit: int = 2  # previous valid knowledge snapshots
    timeout: float = 120.0

    def __post_init__(self):
        if (self.num_agents, self.num_edges) != (6, 6):
            raise ValueError("This six-fragment study requires six agents and six edges.")
        for name in ("simulation_rounds", "population_size", "generations",
                     "fitness_scenarios", "evolution_runs", "test_scenarios",
                     "context_limit", "output_token_limit", "field_size_limit"):
            if getattr(self, name) < 1:
                raise ValueError(f"{name} must be positive")
        if self.population_size < 2 or self.elite_size != 1:
            raise ValueError("Use at least two candidates and exactly one elite.")
        if self.memory_limit < 0 or self.message_size_limit < 160:
            raise ValueError("Memory must be nonnegative; messages need at least 160 bytes.")
        if self.timeout <= 0 or self.temperature < 0 or self.random_seed < 0:
            raise ValueError("Invalid timeout, temperature or random seed")

    @property
    def message_budget(self) -> int:
        # Curriculum: The supplied synthesis compares message volume under matched resource limits.
        # Each undirected edge carries one message in each direction per round.
        return 2 * self.num_edges * self.simulation_rounds

    @property
    def decision_calls(self) -> int:
        return self.num_agents * self.simulation_rounds

    @property
    def candidates_per_run(self) -> int:
        # Generation 0 evaluates P graphs; each later one evaluates P-1 offspring (the elite keeps its score).
        return self.population_size + (self.generations - 1) * (self.population_size - 1)

    def cost_estimate(self) -> dict:
        search = self.evolution_runs * self.candidates_per_run * self.fitness_scenarios
        held_out = self.evolution_runs * 2 * self.test_scenarios
        return {"search_simulations": search, "held_out_simulations": held_out,
                "search_llm_calls": search * self.decision_calls,
                "held_out_llm_calls": held_out * self.decision_calls,
                "total_llm_calls": (search + held_out) * self.decision_calls}

    def to_dict(self) -> dict:
        return asdict(self)


def profile_config(profile: str = "pilot", **overrides) -> Config:
    """Smoke checks mechanics; pilot is the supplied design; research repeats 30 searches."""
    config = Config()
    if profile == "smoke":
        config = replace(config, population_size=3, generations=2, fitness_scenarios=1,
                         evolution_runs=1, test_scenarios=2)
    elif profile == "research":
        config = replace(config, evolution_runs=30)
    elif profile != "pilot":
        raise ValueError(f"Unknown profile: {profile}")
    return replace(config, **{key: value for key, value in overrides.items() if value is not None})
