import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from analysis.audit import audit_experiment
from analysis.experiment import run_experiment, source_manifest
from config import profile_config
from core.task import generate_scenarios
from evolution.algorithm import EvolutionaryAlgorithm
from evolution.fitness import FitnessEvaluator


class EvolutionTests(unittest.TestCase):
    def make_algorithm(self, **overrides):
        config = profile_config("smoke", **overrides)
        evaluator = FitnessEvaluator(generate_scenarios(1, 42, "search"), config)
        return EvolutionaryAlgorithm(config, evaluator, 42)

    def test_initial_population_contains_ring_and_unique_valid_alternatives(self):
        algorithm = self.make_algorithm()
        algorithm.initialize_population()
        self.assertEqual(len({candidate.genotype for candidate in algorithm.population}), 3)
        self.assertTrue(all(candidate.network().validate() for candidate in algorithm.population))
        self.assertTrue(all(len(candidate.genotype) == 6 for candidate in algorithm.population))

    def test_rank_probabilities_and_fair_ties(self):
        algorithm = self.make_algorithm()
        algorithm.initialize_population()
        for candidate, score in zip(algorithm.population, [0.2, 0.5, 0.9]):
            candidate.fitness = score
        np.testing.assert_allclose(algorithm.selection_probabilities(), [1/6, 2/6, 3/6])
        algorithm.population[0].fitness = 0.5
        probabilities = algorithm.selection_probabilities()
        np.testing.assert_allclose(probabilities, [1.5/6, 1.5/6, 3/6])
        self.assertTrue(np.all(probabilities > 0))

    def test_elitism_preserves_best_and_mutation_does_not_touch_parent(self):
        algorithm = self.make_algorithm()
        algorithm.initialize_population()
        algorithm.evaluate_population()
        best = max(algorithm.population, key=lambda candidate: candidate.fitness).clone()
        original = best.genotype
        child = algorithm.mutate(best)
        self.assertEqual(best.genotype, original)
        self.assertNotEqual(child.genotype, original)
        algorithm.next_generation()
        self.assertEqual(algorithm.population[0].genotype, original)
        self.assertEqual(algorithm.population[0].fitness, best.fitness)

    def test_elite_fitness_is_reused_not_re_evaluated(self):
        algorithm = self.make_algorithm(generations=3)
        algorithm.run()
        # P + (g - 1)(P - 1) = 3 + 2 * 2: the elite is never evaluated twice.
        self.assertEqual(algorithm.candidate_evaluations, 7)
        self.assertEqual(algorithm.candidate_evaluations, algorithm.config.candidates_per_run)
        self.assertEqual(len(algorithm.history), 3)

    def test_seed_reproducibility(self):
        first, second = self.make_algorithm(), self.make_algorithm()
        self.assertEqual(first.run().genotype, second.run().genotype)
        self.assertEqual(first.history, second.history)

    def test_paired_experiment_writes_real_counts_and_disjoint_scenario_ids(self):
        with tempfile.TemporaryDirectory() as directory, patch("analysis.experiment.PROJECT_ROOT", Path(directory)):
            result = run_experiment(profile_config("smoke", evolution_runs=2), "deterministic",
                                    "smoke", "test", make_figures=False)
            data = Path(directory) / "results/data"
            metadata = json.loads((data / "test_metadata.json").read_text())
            scenarios = json.loads((data / "test_scenarios.json").read_text())
            self.assertEqual(metadata["status"], "complete")
            self.assertEqual(metadata["actual_counts"]["candidate_evaluations"], 10)
            self.assertEqual(metadata["actual_counts"]["held_out_simulations"], 8)
            self.assertEqual(result["summary"]["paired_difference_run_means"]["n"], 2)
            with (data / "test_search.csv").open() as stream:
                candidate = next(csv.DictReader(stream))
            self.assertEqual(int(candidate["edges"]), 6)
            self.assertEqual(len(json.loads(candidate["edge_list"])), 6)
            with (data / "test_trajectories.csv").open() as stream:
                trajectory = list(csv.DictReader(stream))
            self.assertEqual(json.loads(trajectory[0]["memories"]), [[] for _ in range(6)])
            self.assertEqual(len(json.loads(trajectory[2]["states"])), 6)
            self.assertTrue(all(len(memory) == 2 for memory in json.loads(trajectory[2]["memories"])))
            held = {s["scenario_id"] for s in scenarios["held_out"]}
            search = {s["scenario_id"] for run in scenarios["search"] for s in run["scenarios"]}
            self.assertFalse(held & search)
            with self.assertRaises(FileExistsError):
                run_experiment(profile_config("smoke"), "deterministic", "smoke", "test", make_figures=False)

    def test_source_manifest_only_hashes_project_modules(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("main.py", "config.py", "agents/agent.py", "analysis/audit.py", "tests/test_model.py",
                         "venv/lib/package.py", ".venv/lib/package.py", "analysis/venv/package.py",
                         "results/old_source.py", "unrelated.py"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("pass\n")
            self.assertEqual(set(source_manifest(root)), {
                "main.py", "config.py", "agents/agent.py", "analysis/audit.py", "tests/test_model.py"})

    def test_audit_replays_multi_task_search_and_rejects_changed_csv(self):
        with tempfile.TemporaryDirectory() as directory, patch("analysis.experiment.PROJECT_ROOT", Path(directory)):
            (Path(directory) / "main.py").write_text("# launch-source fixture\n")
            config = profile_config("smoke", fitness_scenarios=2, evolution_runs=2)
            run_experiment(config, "deterministic", "smoke", "test", make_figures=False)
            data = Path(directory) / "results/data"
            audit = audit_experiment("test", data)
            self.assertEqual(audit["status"], "passed")
            self.assertEqual(audit["simulations_checked"], 28)
            self.assertEqual(audit["held_out_budget_and_accuracy_checks_passed"], 8)
            self.assertTrue(audit["memory_traces_available"])
            self.assertEqual(audit["source_archive_files_verified"], 1)
            self.assertEqual(sum(row["candidate_evaluations_replayed"] for row in audit["runs"]), 10)
            self.assertEqual(len(audit["network_diagnostics"]), 4)
            baseline = next(row for row in audit["network_diagnostics"] if row["condition"] == "baseline")
            self.assertEqual(baseline["ideal_reference_fraction"], "5/6")
            self.assertEqual(baseline["measured_reference_fraction"], "5/6")
            self.assertEqual(baseline["reference_gap_mean"], 0)
            self.assertEqual(len(baseline["adjacency_matrix"]), 6)
            path = data / "test_held_out.csv"
            with path.open() as stream:
                rows = list(csv.DictReader(stream))
            rows[0]["incorrect_rate"] = "1.0"
            with path.open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, "CSV incorrect_rate"):
                audit_experiment("test", data)

    def test_audit_rejects_an_unselected_held_out_topology(self):
        with tempfile.TemporaryDirectory() as directory, patch("analysis.experiment.PROJECT_ROOT", Path(directory)):
            run_experiment(profile_config("smoke"), "deterministic", "smoke", "test", make_figures=False)
            data = Path(directory) / "results/data"
            path = data / "test_simulations.jsonl"
            records = [json.loads(line) for line in path.read_text().splitlines()]
            row = next(row for row in records if row["phase"] == "held_out" and row["condition"] == "baseline")
            from core.network import AgentNetwork
            row["edges"] = AgentNetwork().rewire(np.random.default_rng(1)).get_edges()
            path.write_text("".join(json.dumps(record) + "\n" for record in records))
            with self.assertRaisesRegex(ValueError, "Evaluated topology"):
                audit_experiment("test", data)

    def test_audit_rejects_modified_launch_source_archive(self):
        with tempfile.TemporaryDirectory() as directory, patch("analysis.experiment.PROJECT_ROOT", Path(directory)):
            (Path(directory) / "main.py").write_text("# launch-source fixture\n")
            run_experiment(profile_config("smoke"), "deterministic", "smoke", "test", make_figures=False)
            data = Path(directory) / "results/data"
            path = data / "test_source.json"
            archive = json.loads(path.read_text())
            archive["files"]["main.py"] = "# changed after launch\n"
            path.write_text(json.dumps(archive))
            with self.assertRaisesRegex(ValueError, "Archived source hash mismatch"):
                audit_experiment("test", data)
