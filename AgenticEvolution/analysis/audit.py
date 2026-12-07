"""Re-run pilot validation from saved observations, without new LLM calls.

Run: python -m analysis.audit --prefix reproduction_seed42
Original experiment files are read only; derived checks go to *_audit.json.
"""

import argparse
import csv
from dataclasses import fields
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
from math import isclose
from pathlib import Path

import numpy as np
from agents.agent import bounded_message
from analysis.experiment import PROJECT_ROOT, resource_totals, source_manifest, write_csv, write_json
from analysis.metrics import network_diagnostics, paired_summary, propagation_metrics, reconstruction_metrics
from config import Config
from core.network import AgentNetwork
from core.task import Scenario, validate_knowledge
from evolution.algorithm import EvolutionaryAlgorithm


def check(condition: bool, message: str):
    if not condition:
        raise ValueError(message)


def same_number(actual, expected, label):
    check(isclose(float(actual), float(expected), rel_tol=0, abs_tol=1e-10), label)


class RecordedFitnessEvaluator:
    """Replay candidate scores from recorded states and reject a changed search trajectory."""

    # External: The project replays search fitness from saved states, with no inference required.

    def __init__(self, evaluations: list[list[dict]], truths: dict[str, dict]):
        self.recorded = evaluations
        self.truths = truths
        self.evaluations = []

    def evaluate(self, network: AgentNetwork) -> float:
        index = len(self.evaluations)
        check(index < len(self.recorded), "Replay requested an unrecorded candidate")
        results = self.recorded[index]
        for result in results:
            check(AgentNetwork(result["edges"]).get_edges() == network.get_edges(),
                  f"Replay candidate {index} differs from the recorded topology")
        scores = [reconstruction_metrics(row["states"], self.truths[row["scenario_id"]]) for row in results]
        fitness = sum(row["correct_fields"] for row in scores) / sum(row["scored_fields"] for row in scores)
        self.evaluations.append({"fitness": fitness})
        return fitness


def validate_simulation(result: dict, scenario: Scenario, config: Config):
    """Validate observations, exact scores, initial fragments, timing and decision seeds."""
    AgentNetwork(result["edges"]).validate()
    check(result["mode"] in ("llm", "deterministic"), "Unknown agent mode")
    check(result["seed"] == scenario.seed, "Simulation seed does not match its scenario")
    history = result["history"]
    check([step["iteration"] for step in history] == list(range(config.simulation_rounds + 1)),
          "Incomplete simulation trajectory")
    for step in history:
        check(len(step["states"]) == config.num_agents, "Wrong number of recorded agents")
        for state in step["states"]:
            validate_knowledge(state, config.field_size_limit)
        scores = reconstruction_metrics(step["states"], scenario.truth)
        for metric in ("accuracy", "incorrect_rate", "missing_rate"):
            same_number(step[metric], scores[metric], f"Recorded {metric} disagrees with states")
        if "reference_accuracy_fraction" in step:
            previous = history[step["iteration"] - 1]["states"] if step["iteration"] else None
            expected = propagation_metrics(step["states"], scenario.truth, scenario.assignments,
                                           AgentNetwork(result["edges"]), step["iteration"], previous)
            check(all(step.get(key) == value for key, value in expected.items()),
                  "Recorded propagation diagnostics disagree with states and topology")
        check(step["messages"] == 2 * config.num_edges * step["iteration"], "Message budget mismatch")
        expected_calls = config.num_agents * step["iteration"] if result["mode"] == "llm" else 0
        check(step["llm_calls"] == expected_calls, "Decision-call budget mismatch")
        if "memories" in step:
            check(len(step["memories"]) == config.num_agents, "Wrong number of memory traces")
            for memory in step["memories"]:
                check(len(memory) <= config.memory_limit, "Memory cap exceeded")
                for state in memory:
                    validate_knowledge(state, config.field_size_limit)
    for agent_id, state in enumerate(history[0]["states"]):
        known = {field: value for field, value in state.items() if value is not None}
        check(known == scenario.fragment(agent_id), "Initial state contains incorrect or extra private information")
    check(result["states"] == history[-1]["states"], "Final state differs from trajectory")
    for metric in ("accuracy", "incorrect_rate", "missing_rate", "messages", "llm_calls"):
        same_number(result[metric], history[-1][metric], f"Final {metric} differs from trajectory")
    expected = [(t, agent) for t in range(1, config.simulation_rounds + 1) for agent in range(config.num_agents)]
    check([(row["iteration"], row["agent"]) for row in result["decisions"]] == expected,
          "Missing or duplicate decision record")
    for decision in result["decisions"]:
        seed = int(np.random.SeedSequence([scenario.seed, decision["iteration"] - 1, decision["agent"]]).generate_state(1)[0])
        check(decision["seed"] == seed, "Topology-independent inference seed mismatch")
    validate_global_state(result, config)


def validate_global_state(result: dict, config: Config):
    """Check logged S(t) and the actual LLM inputs against the local memory rule."""
    # External: The project audit reconstructs local contexts from the prior global state and graph.
    history = result["history"]
    memory_logged = ["memories" in step for step in history]
    if any(memory_logged):
        check(all(memory_logged), "Incomplete global-state memory history")
        check(history[0]["memories"] == [[] for _ in range(config.num_agents)], "Initial memory must be empty")
        check(result.get("memories") == history[-1]["memories"], "Final memory differs from trajectory")
    network = AgentNetwork(result["edges"])
    for decision in result["decisions"]:
        t, agent = decision["iteration"], decision["agent"]
        before, after = history[t - 1], history[t]
        if all(memory_logged):
            expected = before["memories"][agent]
            if decision["error"] is None:
                expected = ((expected + [before["states"][agent]])[-config.memory_limit:]
                            if config.memory_limit else [])
            check(after["memories"][agent] == expected, "Recorded memory transition disagrees with the agent rule")
        if result["mode"] == "llm" and "context" in decision:
            check(all(memory_logged), "LLM context needs the complete global-state memory history")
            messages = [{"sender": neighbor,
                         **json.loads(bounded_message(before["states"][neighbor], config))}
                        for neighbor in network.get_neighbors(agent)]
            expected_context = {"current_knowledge": before["states"][agent],
                                "private_memory": before["memories"][agent],
                                "recent_messages": messages}
            check(decision["context"] == expected_context, "Recorded LLM decision context disagrees with S(t)")


def audit_experiment(prefix: str, data_dir: Path | None = None) -> dict:
    """Verify a completed full-generation experiment and derive exact-count summaries."""
    check(bool(prefix) and Path(prefix).name == prefix, "Prefix must be a filename")
    data_dir = data_dir or PROJECT_ROOT / "results/data"
    path = lambda suffix: data_dir / f"{prefix}_{suffix}"
    metadata = json.loads(path("metadata.json").read_text())
    check(metadata["status"] == "complete", "Only completed experiments can be audited")
    controls = metadata["config"]
    check(controls.get("mutations_per_offspring", 1) == 1, "Unsupported historical mutation count")
    check(controls.get("candidate_evaluation_budget") is None, "Budgeted historical searches require their launch algorithm")
    config = Config(**{field.name: controls[field.name] for field in fields(Config) if field.name in controls})
    banks = json.loads(path("scenarios.json").read_text())
    selected = json.loads(path("topologies.json").read_text())
    records = [json.loads(line) for line in path("simulations.jsonl").read_text().splitlines()]
    held = {row["scenario_id"]: Scenario(**row) for row in banks["held_out"]}
    check(len(held) == config.test_scenarios, "Held-out task count mismatch")
    check(len(banks["search"]) == config.evolution_runs, "Search run count mismatch")
    search = {bank["run"]: {row["scenario_id"]: Scenario(**row) for row in bank["scenarios"]}
              for bank in banks["search"]}
    check(all(not set(held).intersection(tasks) for tasks in search.values()), "Search/test task IDs overlap")
    selected_edges = {row["run"]: AgentNetwork(row["edges"]).get_edges() for row in selected["runs"]}
    for record in records:
        check(record["phase"] in ("search", "held_out", "reference"), "Unknown recorded phase")
        check(record["run"] in search, "Unknown independent run")
        bank = search[record["run"]] if record["phase"] == "search" else held
        check(record["scenario_id"] in bank, "Scenario appears in the wrong phase")
        if record["phase"] != "search":
            check(record["condition"] in ("baseline", "evolved"), "Unknown held-out condition")
            expected_edges = (AgentNetwork(selected["baseline"]).get_edges() if record["condition"] == "baseline"
                              else selected_edges[record["run"]])
            check(AgentNetwork(record["edges"]).get_edges() == expected_edges, "Evaluated topology differs from selected condition")
        expected_mode = "deterministic" if record["phase"] == "reference" else metadata["mode"]
        check(record["mode"] == expected_mode, "Agent mode differs from experimental condition")
        validate_simulation(record, bank[record["scenario_id"]], config)

    runs = []
    for bank in banks["search"]:
        run = bank["run"]
        candidates = [row for row in records if row["phase"] == "search" and row["run"] == run]
        ids = sorted({row["evaluation_id"] for row in candidates})
        check(ids == list(range(config.candidates_per_run)), "Candidate evaluation IDs/count mismatch")
        evaluations = [[row for row in candidates if row["evaluation_id"] == index] for index in ids]
        for evaluation in evaluations:
            check(len(evaluation) == config.fitness_scenarios
                  and {row["scenario_id"] for row in evaluation} == set(search[run]), "Candidate task bank mismatch")
        evaluator = RecordedFitnessEvaluator(evaluations, {key: task.truth for key, task in search[run].items()})
        best = EvolutionaryAlgorithm(config, evaluator, bank["evolution_seed"]).run()
        saved = next(row for row in selected["runs"] if row["run"] == run)
        check(best.genotype == AgentNetwork(saved["edges"]).get_edges(), "Selected topology changed in exact-count replay")
        check(len(evaluator.evaluations) == len(evaluations), "Replay left candidates unevaluated")
        same_number(best.fitness, saved["search_fitness"], "Selected search fitness disagrees with recorded states")
        runs.append({"run": run, "candidate_evaluations_replayed": len(evaluations),
                     "same_all_evaluated_topologies": True, "same_selected_topology": True,
                     "exact_search_fitness": best.fitness})

    held_rows, references = [], []
    for record in records:
        if record["phase"] not in ("held_out", "reference"):
            continue
        scores = reconstruction_metrics(record["states"], held[record["scenario_id"]].truth)
        row = {"run": record["run"], "condition": record["condition"],
               "scenario_id": record["scenario_id"], **scores}
        (held_rows if record["phase"] == "held_out" else references).append(row)
    check(len(held_rows) == 2 * config.evolution_runs * config.test_scenarios, "Held-out simulation count mismatch")
    summary = paired_summary(held_rows)
    if references:
        check(len(references) == len(held_rows), "Incomplete deterministic reference pairs")
        paired_summary(references)
    with path("held_out.csv").open(newline="") as stream:
        csv_rows = list(csv.DictReader(stream))
    check(len(csv_rows) == len(held_rows), "Held-out CSV row count mismatch")
    by_key = {(row["run"], row["scenario_id"], row["condition"]): row for row in held_rows}
    seen = set()
    for row in csv_rows:
        key = (int(row["run"]), row["scenario_id"], row["condition"])
        check(key in by_key and key not in seen, "Duplicate or unknown held-out CSV row")
        seen.add(key)
        for metric in ("accuracy", "incorrect_rate", "missing_rate"):
            same_number(row[metric], by_key[key][metric], f"Held-out CSV {metric} differs from raw states")
        check(int(row["messages"]) == config.message_budget and int(row["llm_calls"]) ==
              (config.decision_calls if metadata["mode"] == "llm" else 0), "Held-out CSV budget mismatch")

    original = json.loads(path("summary.json").read_text())
    for metric in ("baseline_run_means", "evolved_run_means", "paired_difference_run_means"):
        same_number(summary[metric]["mean"], original[metric]["mean"], "Stored summary mean differs from raw states")
    for phase, key in (("search", "search_cost"), ("held_out", "held_out_cost")):
        totals = resource_totals([row for row in records if row["phase"] == phase])
        for name, value in totals.items():
            same_number(value, original[key][name], f"Stored {phase} {name} total mismatch")

    archived = path("source.json")
    archive_verified = None
    if archived.exists():
        files = json.loads(archived.read_text())["files"]
        check(set(files) == set(metadata["source_sha256"]), "Archived source manifest differs")
        for name, content in files.items():
            check(hashlib.sha256(content.encode()).hexdigest() == metadata["source_sha256"][name],
                  f"Archived source hash mismatch: {name}")
        archive_verified = len(files)
    return {"prefix": prefix, "mode": metadata["mode"],
            "audited_utc": datetime.now(timezone.utc).isoformat(), "status": "passed",
            "audit_source_sha256": source_manifest(PROJECT_ROOT), "runs": runs,
            "simulations_checked": len(records), "held_out_budget_and_accuracy_checks_passed": len(held_rows),
            "source_archive_files_verified": archive_verified, "summary": summary,
            "network_diagnostics": network_diagnostics(records, held, config.simulation_rounds),
            "reference_exact_counts": [{"run": row["run"], "condition": row["condition"],
                                         "scenario_id": row["scenario_id"],
                                         "correct_fields": row["correct_fields"], "scored_fields": row["scored_fields"],
                                         "accuracy_fraction": str(Fraction(row["correct_fields"], row["scored_fields"]))}
                                        for row in references],
            "maximum_reported_prompt_tokens": max((decision["input_tokens"] or 0 for row in records
                                                    for decision in row["decisions"]), default=0),
            "memory_traces_available": all("memories" in step for row in records for step in row["history"]),
            "llm_decisions_with_recorded_context": sum(decision.get("context") is not None
                                                      for row in records for decision in row["decisions"]),
            "note": "Recomputed from saved states using integer field counts; no new inference and no modification of original experiment files."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", default="reproduction_seed42")
    args = parser.parse_args()
    audit = audit_experiment(args.prefix)
    data_dir = PROJECT_ROOT / "results/data"
    write_json(data_dir / f"{args.prefix}_audit.json", audit)
    rows = []
    for condition, metrics in audit["summary"]["condition_metrics"].items():
        for run in audit["runs"]:
            row = {"run": run["run"], "condition": condition}
            for metric, values in metrics.items():
                stats = next(stats for stats in values["per_run"] if stats["run"] == run["run"])
                row.update({"tasks": stats["n"], f"{metric}_mean": stats["mean"], f"{metric}_task_sd": stats["sd"]})
            rows.append(row)
    write_csv(data_dir / f"{args.prefix}_condition_metrics.csv", rows)
    write_csv(data_dir / f"{args.prefix}_network_analysis.csv", audit["network_diagnostics"])
    from analysis.visualization import plot_network_diagnostics
    plot_network_diagnostics(audit["network_diagnostics"],
                             PROJECT_ROOT / "results/figures" / f"{args.prefix}_network_analysis.png", audit["mode"])
    print(f"Audit passed: {len(audit['runs'])} searches; {audit['simulations_checked']} simulations; "
          f"{audit['held_out_budget_and_accuracy_checks_passed']} held-out budget checks. No new LLM calls.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, StopIteration) as error:
        raise SystemExit(f"Audit failed: {error}") from error
