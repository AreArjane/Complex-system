"""Independent topology searches followed by paired, untouched held-out evaluation."""

import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
from time import perf_counter
import numpy as np
from agents.llm import LLMClient, SYSTEM_PROMPT
from analysis.metrics import paired_summary
from config import Config
from core.network import AgentNetwork
from core.simulation import Simulation
from core.task import generate_scenarios
from evolution.algorithm import EvolutionaryAlgorithm
from evolution.fitness import FitnessEvaluator

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def source_manifest(root: Path) -> dict[str, str]:
    """Hash the explicit project modules and tests, excluding environments and outputs."""
    # External: The project uses SHA-256 and an explicit source list to record launch provenance.
    paths = [root / name for name in ("main.py", "config.py")]
    for package in ("agents", "core", "evolution", "analysis", "tests"):
        paths.extend((root / package).glob("*.py"))
    return {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(paths) if path.is_file() and not path.is_symlink()}


def write_json(path: Path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def write_csv(path: Path, rows: list[dict]):
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({key: json.dumps(value) if isinstance(value, (dict, list, tuple)) else value
                             for key, value in row.items()})


def scalar_row(result: dict) -> dict:
    excluded = {"history", "states", "memories", "decisions", "network", "edges"}
    return {key: value for key, value in result.items() if key not in excluded} | {
        "characteristic_path_length": result["network"]["characteristic_path_length"],
        "diameter": result["network"]["diameter"], "clustering": result["network"]["clustering"]}


def trajectory_rows(result: dict, run: int, condition: str) -> list[dict]:
    """Export complete S(t) and the local contexts used to reach that recorded step."""
    # External: This export pairs the project's complete state snapshot with the decisions that produced it.
    return [{"run": run, "condition": condition, "scenario_id": result["scenario_id"], **step,
             "decision_contexts": [{"agent": decision["agent"], "context": decision["context"]}
                                   for decision in result["decisions"]
                                   if decision["iteration"] == step["iteration"]
                                   and decision.get("context") is not None]}
            for step in result["history"]]


def resource_totals(results: list[dict]) -> dict:
    keys = ("messages", "message_bytes", "llm_calls", "input_tokens", "output_tokens",
            "token_unknown_calls", "failures", "elapsed_seconds")
    return {key: sum(result[key] for result in results) for key in keys} | {"simulations": len(results)}


def reproducibility_metadata(config: Config, mode: str, profile: str, llm=None) -> dict:
    return {"started_utc": datetime.now(timezone.utc).isoformat(), "mode": mode, "profile": profile,
            "config": config.to_dict(), "planned_cost": config.cost_estimate(),
            "python": platform.python_version(), "platform": platform.platform(),
            "dependencies": {name: importlib.metadata.version(name)
                             for name in ("numpy", "networkx", "matplotlib")},
            "source_sha256": source_manifest(PROJECT_ROOT),
            "source_scope": "main.py, config.py, and direct Python modules in agents/core/evolution/analysis/tests; no environments or results",
            "global_state_export": {"knowledge": "history[t].states[i] = K_i(t)",
                                    "memory": "history[t].memories[i] = M_i(t)",
                                    "agent_index": "i is agent_id, in order 0 through 5",
                                    "decision_context": "decisions for iteration t+1 use S(t); CSV decision_contexts on row t+1 record these inputs"},
            "llm": llm.metadata() if llm else None,
            "system_prompt": SYSTEM_PROMPT if mode == "llm" else None,
            "failure_policy": "One attempted call; invalid/failed output preserves prior state; no retry or factual repair.",
            "status": "running"}


def run_experiment(config: Config, mode="llm", profile="pilot", output_prefix: str | None = None,
                   deterministic_reference=False, make_figures=True) -> dict:
    llm = LLMClient(config) if mode == "llm" else None
    metadata = reproducibility_metadata(config, mode, profile, llm)
    prefix = output_prefix or f"{mode}_{profile}_{datetime.now(timezone.utc):%Y%m%dT%H%M%S%fZ}"
    if Path(prefix).name != prefix or not prefix:
        raise ValueError("Output prefix must be a filename, not a path")
    data_dir, figure_dir = PROJECT_ROOT / "results/data", PROJECT_ROOT / "results/figures"
    data_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)
    if any(data_dir.glob(prefix + "_*")):
        raise FileExistsError(f"Output prefix already exists: {prefix}")
    path = lambda name: data_dir / f"{prefix}_{name}"
    source_files = {name: (PROJECT_ROOT / name).read_bytes().decode("utf-8")
                    for name in metadata["source_sha256"]}
    for name, content in source_files.items():
        if hashlib.sha256(content.encode("utf-8")).hexdigest() != metadata["source_sha256"][name]:
            raise RuntimeError(f"Source changed during launch: {name}; start the experiment again")
    write_json(path("source.json"), {"purpose": "Exact project source at experiment launch", "files": source_files})
    metadata["source_archive"] = path("source.json").name
    write_json(path("metadata.json"), metadata)
    # Curriculum: The supplied synthesis recommends repeated trials with matched test tasks.
    # External: The project uses separate NumPy seed domains for search, evaluation and ordering.
    held_seed = int(np.random.SeedSequence([config.random_seed, 2000]).generate_state(1)[0])
    held_out = generate_scenarios(config.test_scenarios, held_seed, "held-out")
    scenario_record = {"held_out": [scenario.to_dict() for scenario in held_out], "search": []}
    write_json(path("scenarios.json"), scenario_record)
    rows, trajectories, evolution_rows, search_rows, references = [], [], [], [], []
    # Baseline (fixed ring): every run uses the same six-node ring as its control.
    topologies = {"baseline": AgentNetwork().get_edges(), "runs": []}
    search_results, evaluation_results = [], []
    started = perf_counter()
    try:
        with path("simulations.jsonl").open("w", encoding="utf-8") as raw:
            def record(phase, run, condition, result, evaluation_id=None):
                entry = {"phase": phase, "run": run, "condition": condition,
                         "evaluation_id": evaluation_id, **result}
                raw.write(json.dumps(entry, allow_nan=False) + "\n")
                raw.flush()

            for run in range(config.evolution_runs):
                search_seed = int(np.random.SeedSequence([config.random_seed, 1000, run]).generate_state(1)[0])
                evolution_seed = int(np.random.SeedSequence([config.random_seed, 3000, run]).generate_state(1)[0])
                search_scenarios = generate_scenarios(config.fitness_scenarios, search_seed, f"search-{run}")
                scenario_record["search"].append({"run": run, "search_seed": search_seed,
                                                  "evolution_seed": evolution_seed,
                                                  "scenarios": [s.to_dict() for s in search_scenarios]})
                write_json(path("scenarios.json"), scenario_record)
                evaluator = FitnessEvaluator(search_scenarios, config, mode, llm)
                algorithm = EvolutionaryAlgorithm(config, evaluator, evolution_seed)
                print(f"Run {run + 1}/{config.evolution_runs}: evolving on {len(search_scenarios)} search tasks", flush=True)
                # Evolved: freeze the winning graph from this independent search before evaluation.
                best = algorithm.run()
                network = best.network()
                topologies["runs"].append({"run": run, "edges": best.genotype, "search_fitness": best.fitness,
                                           "measurements": network.measurements()})
                for generation in algorithm.history:
                    evolution_rows.append({"run": run, **generation})
                for evaluation in evaluator.evaluations:
                    costs = resource_totals(evaluation["results"])
                    search_rows.append({"run": run, "evaluation_id": evaluation["evaluation_id"],
                                        "fitness": evaluation["fitness"], "edge_list": evaluation["edges"],
                                        **AgentNetwork(evaluation["edges"]).measurements(), **costs})
                    for result in evaluation["results"]:
                        search_results.append(result)
                        record("search", run, "candidate", result, evaluation["evaluation_id"])
                # External: The project randomises the order of the two conditions within every test pair.
                order_rng = np.random.default_rng(np.random.SeedSequence([config.random_seed, 4000, run]))
                for scenario in held_out:
                    order = ["baseline", "evolved"]
                    if order_rng.integers(2):
                        order.reverse()
                    for position, condition in enumerate(order):
                        # Baseline: a fresh copy of the fixed ring. Evolved: the graph selected above.
                        # Both receive the same held-out task, agent rule and round budget.
                        graph = AgentNetwork() if condition == "baseline" else network
                        result = Simulation(graph, scenario, config, mode, llm).run()
                        assert result["messages"] == config.message_budget
                        assert result["llm_calls"] == (config.decision_calls if mode == "llm" else 0)
                        evaluation_results.append(result)
                        rows.append({"run": run, "condition": condition, "order_in_pair": position,
                                     **scalar_row(result)})
                        trajectories.extend(trajectory_rows(result, run, condition))
                        record("held_out", run, condition, result)
                        if deterministic_reference and mode == "llm":
                            reference = Simulation(graph, scenario, config, "deterministic").run()
                            references.append({"run": run, "condition": condition, **scalar_row(reference)})
                            record("reference", run, condition, reference)
                write_csv(path("held_out.csv"), rows)
                write_csv(path("trajectories.csv"), trajectories)
                write_csv(path("evolution.csv"), evolution_rows)
                write_csv(path("search.csv"), search_rows)
                if references:
                    write_csv(path("deterministic_reference.csv"), references)
                write_json(path("topologies.json"), topologies)
                differences = paired_summary(rows)["per_run"][-1]["paired_difference_across_scenarios"]
                print(f"Run {run + 1}: search fitness={best.fitness:.3f}; held-out paired difference={differences['mean']:+.3f}", flush=True)
        summary = paired_summary(rows)
        summary.update({"mode": mode, "profile": profile, "independent_searches": config.evolution_runs,
                        "held_out_tasks_per_search": config.test_scenarios,
                        "search_cost": resource_totals(search_results),
                        "held_out_cost": resource_totals(evaluation_results),
                        "full_reconstruction": {condition: {
                            "achieved_at_any_iteration": sum(row["first_complete_iteration"] is not None for row in rows if row["condition"] == condition),
                            "complete_at_final_iteration": sum(row["final_complete"] for row in rows if row["condition"] == condition),
                            "not_achieved": sum(row["first_complete_iteration"] is None for row in rows if row["condition"] == condition),
                            "note": "Null first_complete_iteration is a censored non-completion, not zero rounds."}
                            for condition in ("baseline", "evolved")},
                        "wall_seconds": perf_counter() - started})
        write_json(path("summary.json"), summary)
        if make_figures:
            from analysis.visualization import plot_experiment
            plot_experiment(rows, trajectories, evolution_rows, search_rows, topologies, figure_dir, prefix, mode)
        metadata.update(status="complete", completed_utc=datetime.now(timezone.utc).isoformat(),
                        actual_wall_seconds=perf_counter() - started, actual_counts={
                            "candidate_evaluations": len(search_rows),
                            "search_simulations": len(search_results), "held_out_simulations": len(rows)},
                        inference_failures=sum(row["failures"] for row in search_results + evaluation_results))
        write_json(path("metadata.json"), metadata)
        print(f"Saved {prefix}; summary: {path('summary.json')}", flush=True)
        return {"prefix": prefix, "summary": summary, "data_dir": str(data_dir)}
    except BaseException as error:
        metadata.update(status="interrupted" if isinstance(error, KeyboardInterrupt) else "failed",
                        error=f"{type(error).__name__}: {error}", actual_wall_seconds=perf_counter() - started)
        write_json(path("metadata.json"), metadata)
        raise
