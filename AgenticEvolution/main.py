"""Command-line entry point for simulation, evolution and paired experiments."""

import argparse
import json
from pathlib import Path
from agents.llm import LLMClient
from analysis.experiment import (PROJECT_ROOT, reproducibility_metadata, run_experiment,
                                 trajectory_rows, write_csv, write_json)
from config import profile_config
from core.network import AgentNetwork
from core.simulation import Simulation
from core.task import generate_scenarios
from evolution.algorithm import EvolutionaryAlgorithm
from evolution.fitness import FitnessEvaluator


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["deterministic", "llm", "evolve", "experiment", "visualize"], default="deterministic")
    parser.add_argument("--profile", choices=["smoke", "pilot", "research"], default="pilot")
    parser.add_argument("--agent-mode", choices=["deterministic", "llm"], default="llm", help="Agent rule for evolve/experiment")
    for flag, dest in [("model", "model"), ("seed", "random_seed"), ("runs", "evolution_runs"),
                       ("test-scenarios", "test_scenarios"), ("fitness-scenarios", "fitness_scenarios"),
                       ("population", "population_size"), ("generations", "generations"),
                       ("rounds", "simulation_rounds")]:
        parser.add_argument(f"--{flag}", dest=dest, type=str if flag == "model" else int)
    parser.add_argument("--output-prefix", help="Unique filename prefix for experiment outputs")
    parser.add_argument("--topology-file", type=Path, help="Saved *_topologies.json or evolution JSON")
    parser.add_argument("--deterministic-reference", action="store_true", help="Also evaluate selected topologies using the explicit rule")
    parser.add_argument("--dry-run", action="store_true", help="Print planned counts without contacting Ollama")
    return parser.parse_args()


def main():
    args = parse_args()
    config = profile_config(args.profile, **{key: getattr(args, key) for key in (
        "model", "random_seed", "evolution_runs", "test_scenarios", "fitness_scenarios",
        "population_size", "generations", "simulation_rounds")})
    if args.dry_run:
        print(json.dumps({"config": config.to_dict(), "experiment_cost": config.cost_estimate()}, indent=2))
        return
    (PROJECT_ROOT / "results/data").mkdir(parents=True, exist_ok=True)
    if args.mode == "experiment":
        run_experiment(config, args.agent_mode, args.profile, args.output_prefix, args.deterministic_reference)
    elif args.mode == "evolve":
        client = LLMClient(config) if args.agent_mode == "llm" else None
        metadata = reproducibility_metadata(config, args.agent_mode, args.profile, client)
        scenarios = generate_scenarios(config.fitness_scenarios, config.random_seed, "standalone-search")
        evaluator = FitnessEvaluator(scenarios, config, args.agent_mode, client)
        algorithm = EvolutionaryAlgorithm(config, evaluator, config.random_seed)
        # Evolved: standalone search saves the selected network's edge list for reuse.
        best = algorithm.run()
        destination = PROJECT_ROOT / "results/data" / f"{args.agent_mode}_evolution_seed{config.random_seed}.json"
        write_json(destination, {"metadata": metadata | {"status": "complete"}, "edges": best.genotype,
                                 "fitness": best.fitness, "history": algorithm.history,
                                 "evaluations": evaluator.evaluations, "scenarios": [s.to_dict() for s in scenarios]})
        print(f"Best search fitness {best.fitness:.3f}; saved {destination}")
    elif args.mode == "visualize":
        from analysis.visualization import interactive_simulation
        edges = None
        if args.topology_file:
            # Evolved: load a previously selected graph for the visualiser's topology switch.
            saved = json.loads(args.topology_file.read_text())
            if "edges" in saved:
                edges = saved["edges"]
            else:
                # Same display rule as the figures: the first selected graph that differs from the ring.
                ring = AgentNetwork().get_edges()
                edges = next((run["edges"] for run in saved["runs"]
                              if AgentNetwork(run["edges"]).get_edges() != ring), saved["runs"][0]["edges"])
        interactive_simulation(config, generate_scenarios(1, config.random_seed, "interactive")[0], edges)
    else:
        client = LLMClient(config) if args.mode == "llm" else None
        metadata = reproducibility_metadata(config, args.mode, args.profile, client)
        # Baseline (fixed ring): the single deterministic and LLM modes both run the ring.
        result = Simulation(AgentNetwork(), generate_scenarios(1, config.random_seed, "single")[0], config, args.mode, client).run()
        destination = PROJECT_ROOT / "results/data" / f"{args.mode}_simulation_seed{config.random_seed}.json"
        write_json(destination, {"metadata": metadata | {"status": "complete"}, "result": result})
        write_csv(destination.with_suffix(".csv"), trajectory_rows(result, 0, "baseline"))
        print(json.dumps({key: value for key, value in result.items()
                          if key not in ("history", "states", "memories", "decisions", "edges", "network")}, indent=2))
        print(f"Saved {destination} and {destination.with_suffix('.csv')}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        raise SystemExit(f"Cannot complete requested run: {error}") from error
