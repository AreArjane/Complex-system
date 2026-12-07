"""Evaluator-only exact-match measurements and paired descriptive summaries."""

from fractions import Fraction
import numpy as np
from core.task import FIELDS


def reconstruction_metrics(states: list[dict], truth: dict) -> dict:
    # Curriculum: The supplied synthesis measures accuracy against known outcomes.
    # External: The project scores each field as exact-match correct, incorrect or missing.
    correct_counts, incorrect, missing = [], 0, 0
    for state in states:
        correct_counts.append(sum(state[field] == truth[field] for field in FIELDS))
        incorrect += sum(state[field] is not None and state[field] != truth[field] for field in FIELDS)
        missing += sum(state[field] is None for field in FIELDS)
    total = len(states) * len(FIELDS)
    individual = [count / len(FIELDS) for count in correct_counts]
    return {"accuracy": sum(correct_counts) / total, "individual_accuracy": individual,
            "correct_fields": sum(correct_counts), "scored_fields": total,
            "complete_agent_fraction": sum(count == len(FIELDS) for count in correct_counts) / len(states),
            "incorrect_rate": incorrect / total, "missing_rate": missing / total}


def propagation_metrics(states, truth, assignments, network, iteration, previous_states=None) -> dict:
    """Explain reconstruction using ideal reachability and observed knowledge transitions.

    Reachability assumes faithful, untruncated propagation. It is a structural reference,
    not an LLM accuracy ceiling: an agent can guess a correct value outside its reach.
    """
    # External: The project maps fields to their original owners and crosses matrix reachability
    # with correct, incorrect and missing values. Adjacent snapshots identify state transitions.
    if len(states) != len(network.node_order) or tuple(sorted(assignments)) != tuple(sorted(FIELDS)):
        raise ValueError("Each node must own one unique task field")
    owners = [assignments.index(field) for field in FIELDS]
    reachable = network.reachability(iteration)[:, owners]
    correct = np.asarray([[state[field] == truth[field] for field in FIELDS] for state in states])
    missing = np.asarray([[state[field] is None for field in FIELDS] for state in states])
    incorrect = ~correct & ~missing
    total = correct.size
    reachable_count = int(reachable.sum())
    counts = {f"{location}_{outcome}_fields": int(np.count_nonzero(mask & outcome_mask))
              for location, mask in (("reachable", reachable), ("outside_reach", ~reachable))
              for outcome, outcome_mask in (("correct", correct), ("incorrect", incorrect), ("missing", missing))}
    if previous_states is None:
        lost_wrong = lost_missing = filled_wrong = 0
    else:
        previous_correct = np.asarray([[state[field] == truth[field] for field in FIELDS]
                                       for state in previous_states])
        lost_wrong = int(np.count_nonzero(previous_correct & incorrect))
        lost_missing = int(np.count_nonzero(previous_correct & missing))
        previous_missing = np.asarray([[state[field] is None for field in FIELDS] for state in previous_states])
        filled_wrong = int(np.count_nonzero(previous_missing & incorrect))
    return {"reference_reachable_fields": reachable_count,
            "reference_accuracy": reachable_count / total,
            "reference_accuracy_fraction": str(Fraction(reachable_count, total)),
            "reference_gap": (reachable_count - int(correct.sum())) / total,
            **counts, "correct_to_incorrect_events": lost_wrong, "correct_to_missing_events": lost_missing,
            "missing_to_incorrect_events": filled_wrong}


def network_diagnostics(records: list[dict], scenarios: dict, rounds: int) -> list[dict]:
    """Join graph structure, exact reference fractions and measured errors per search/condition."""
    # External: Project-specific analysis joins the fixed ring and selected graph's held-out results
    # with exact Fraction scores and observed error transitions from the saved records.
    from core.network import AgentNetwork

    rows = []
    held_out = [row for row in records if row["phase"] == "held_out"]
    for run in sorted({row["run"] for row in held_out}):
        for condition in ("baseline", "evolved"):
            selected = [row for row in held_out if row["run"] == run and row["condition"] == condition]
            network = AgentNetwork(selected[0]["edges"])
            diagnostics, transitions, scores = [], [], []
            for result in selected:
                scenario = scenarios[result["scenario_id"]]
                diagnostics.append(propagation_metrics(result["states"], scenario.truth, scenario.assignments,
                                                       network, rounds))
                scores.append(reconstruction_metrics(result["states"], scenario.truth))
                for before, after in zip(result["history"], result["history"][1:]):
                    transitions.append(propagation_metrics(after["states"], scenario.truth, scenario.assignments,
                                                          network, after["iteration"], before["states"]))
            reference = [row for row in records if row["phase"] == "reference"
                         and row["run"] == run and row["condition"] == condition]
            if not reference and all(row["mode"] == "deterministic" for row in selected):
                reference = selected
            reference_scores = [reconstruction_metrics(row["states"], scenarios[row["scenario_id"]].truth)
                                for row in reference]
            measured_fraction = (str(Fraction(sum(row["correct_fields"] for row in reference_scores),
                                              sum(row["scored_fields"] for row in reference_scores)))
                                 if reference_scores else None)
            row = {"run": run, "condition": condition, "tasks": len(selected), **network.measurements(),
                   "ideal_reference_fraction": diagnostics[0]["reference_accuracy_fraction"],
                   "measured_reference_fraction": measured_fraction}
            for metric in ("accuracy", "incorrect_rate", "missing_rate"):
                stats = describe(score[metric] for score in scores)
                row.update({f"{metric}_mean": stats["mean"], f"{metric}_task_sd": stats["sd"]})
            for metric in ("reference_gap", "reachable_correct_fields", "reachable_incorrect_fields",
                           "reachable_missing_fields", "outside_reach_correct_fields",
                           "outside_reach_incorrect_fields", "outside_reach_missing_fields"):
                row[f"{metric}_mean"] = describe(value[metric] for value in diagnostics)["mean"]
            for metric in ("correct_to_incorrect_events", "correct_to_missing_events", "missing_to_incorrect_events"):
                row[metric] = sum(value[metric] for value in transitions)
            rows.append(row)
    return rows


def describe(values) -> dict:
    # Curriculum: The supplied synthesis recommends reporting means and variation across runs.
    # External: NumPy computes sample SD with ddof=1, which uses n−1 in the denominator.
    values = list(values)
    return {"n": len(values), "mean": float(np.mean(values)) if values else None,
            "sd": float(np.std(values, ddof=1)) if len(values) > 1 else None}


def condition_metrics(rows: list[dict]) -> dict:
    """Keep task variation and variation across search means separate for each rate."""
    result = {}
    for condition in sorted({row["condition"] for row in rows}):
        selected = [row for row in rows if row["condition"] == condition]
        result[condition] = {}
        for metric in ("accuracy", "incorrect_rate", "missing_rate"):
            if not all(metric in row for row in selected):
                continue
            runs = [{"run": run, **describe(row[metric] for row in selected if row["run"] == run)}
                    for run in sorted({row["run"] for row in selected})]
            result[condition][metric] = {"per_run": runs,
                                         "run_means": describe(row["mean"] for row in runs)}
    return result


def paired_summary(rows: list[dict]) -> dict:
    # Curriculum: The supplied synthesis recommends matching scenarios across conditions.
    # External: This project subtracts ring from selected accuracy within each task and
    # separately summarises task variation and variation across independent search means.
    pairs = {}
    for row in rows:
        pair = pairs.setdefault((row["run"], row["scenario_id"]), {})
        if row["condition"] in pair:
            raise ValueError("Duplicate condition in a held-out scenario pair")
        pair[row["condition"]] = row["accuracy"]
    if any(set(pair) != {"baseline", "evolved"} for pair in pairs.values()):
        raise ValueError("Every held-out scenario needs both conditions")
    runs = []
    for run in sorted({key[0] for key in pairs}):
        selected = [pair for key, pair in pairs.items() if key[0] == run]
        differences = [pair["evolved"] - pair["baseline"] for pair in selected]
        runs.append({"run": run,
                     "baseline_across_scenarios": describe(pair["baseline"] for pair in selected),
                     "evolved_across_scenarios": describe(pair["evolved"] for pair in selected),
                     "paired_difference_across_scenarios": describe(differences)})
    return {"per_run": runs, "condition_metrics": condition_metrics(rows),
            "baseline_run_means": describe(x["baseline_across_scenarios"]["mean"] for x in runs),
            "evolved_run_means": describe(x["evolved_across_scenarios"]["mean"] for x in runs),
            "paired_difference_run_means": describe(x["paired_difference_across_scenarios"]["mean"] for x in runs),
            "interpretation": "SDs within runs describe task variation. SD of run means describes independent searches; repeated tasks are not independent searches. No significance test performed."}
