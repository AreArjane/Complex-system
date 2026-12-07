"""Synthetic six-field reconstruction tasks, with evaluator-only answers."""

from dataclasses import dataclass
import numpy as np

FIELDS = ("destination", "departure_day", "transport", "departure_time",
          "platform", "reference_code")


def empty_knowledge() -> dict[str, str | None]:
    return dict.fromkeys(FIELDS)


def validate_knowledge(knowledge, max_chars: int = 64) -> dict[str, str | None]:
    """Check structure only; never compare an agent answer with hidden truth."""
    # External: The project schema requires one bounded string or null per field.
    if not isinstance(knowledge, dict) or set(knowledge) != set(FIELDS):
        raise ValueError("Knowledge must contain exactly the six task fields")
    for value in knowledge.values():
        if value is not None and (not isinstance(value, str) or not value or len(value) > max_chars):
            raise ValueError("Each value must be null or one bounded nonempty string")
    return {field: knowledge[field] for field in FIELDS}


@dataclass
class Scenario:
    """Evaluator-owned ground truth and one separate private fragment per agent."""

    scenario_id: str
    seed: int
    truth: dict[str, str]
    assignments: tuple[str, ...]

    def fragment(self, agent_id: int) -> dict[str, str]:
        field = self.assignments[agent_id]
        return {field: self.truth[field]}

    def to_dict(self) -> dict:
        return {"scenario_id": self.scenario_id, "seed": self.seed,
                "truth": self.truth.copy(), "assignments": list(self.assignments)}


def generate_scenarios(count: int, seed: int, prefix: str) -> list[Scenario]:
    # Curriculum: The supplied synthesis proposes distributed-information tasks with known answers.
    # External: The travel-record generator uses NumPy to sample values and permute field owners.
    rng = np.random.default_rng(seed)
    scenarios = []
    for index in range(count):
        truth = {
            "destination": str(rng.choice(["Oslo", "Bergen", "Trondheim", "Halden", "Moss"])),
            "departure_day": str(rng.choice(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])),
            "transport": str(rng.choice(["Train", "Bus", "Ferry", "Tram"])),
            "departure_time": f"{rng.integers(6, 22):02d}:{int(rng.choice([0, 15, 30, 45])):02d}",
            "platform": str(rng.integers(1, 13)),
            "reference_code": f"{rng.choice(list('ABCDEFGHJKLMNPQRSTUVWXYZ'))}{rng.integers(1000, 10000)}",
        }
        scenarios.append(Scenario(f"{prefix}-{index:03d}", int(rng.integers(0, 2**31)),
                                  truth, tuple(str(x) for x in rng.permutation(FIELDS))))
    return scenarios
