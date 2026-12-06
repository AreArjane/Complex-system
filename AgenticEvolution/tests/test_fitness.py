import unittest
from analysis.metrics import paired_summary, propagation_metrics, reconstruction_metrics
from config import Config
from core.network import AgentNetwork
from core.task import empty_knowledge, generate_scenarios, validate_knowledge
from evolution.fitness import FitnessEvaluator


class FitnessTests(unittest.TestCase):
    def setUp(self):
        self.scenario = generate_scenarios(1, 42, "test")[0]

    def test_perfect_reconstruction_is_one(self):
        metrics = reconstruction_metrics([self.scenario.truth.copy() for _ in range(6)], self.scenario.truth)
        self.assertEqual(metrics["accuracy"], 1.0)
        self.assertEqual(metrics["complete_agent_fraction"], 1.0)

    def test_equal_correct_counts_have_exactly_equal_fitness(self):
        fields = list(self.scenario.truth)
        def states(counts):
            return [empty_knowledge() | {field: self.scenario.truth[field] for field in fields[:count]}
                    for count in counts]
        first = reconstruction_metrics(states([4, 4, 4, 4, 4, 3]), self.scenario.truth)
        second = reconstruction_metrics(states([6, 6, 6, 5, 0, 0]), self.scenario.truth)
        self.assertEqual(first["accuracy"], second["accuracy"])
        self.assertEqual(first["accuracy"], 23/36)

    def test_missing_and_wrong_receive_no_credit(self):
        state = empty_knowledge() | {"destination": "Wrong", "transport": self.scenario.truth["transport"]}
        metrics = reconstruction_metrics([state for _ in range(6)], self.scenario.truth)
        self.assertAlmostEqual(metrics["accuracy"], 1/6)
        self.assertAlmostEqual(metrics["incorrect_rate"], 1/6)
        self.assertAlmostEqual(metrics["missing_rate"], 4/6)
        self.assertAlmostEqual(metrics["accuracy"] + metrics["incorrect_rate"] + metrics["missing_rate"], 1)

    def test_fitness_is_mean_of_search_scenarios_and_bounded(self):
        evaluator = FitnessEvaluator(generate_scenarios(3, 42, "search"), Config())
        score = evaluator.evaluate(AgentNetwork())
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 1)
        self.assertAlmostEqual(score, 5/6)
        self.assertEqual(len(evaluator.evaluations[0]["results"]), 3)

    def test_multiple_guesses_are_rejected(self):
        with self.assertRaises(ValueError):
            validate_knowledge(empty_knowledge() | {"platform": ["4", "5"]})

    def test_reference_is_an_exact_fraction_from_integer_reachable_pairs(self):
        states = [empty_knowledge() | self.scenario.fragment(i) for i in range(6)]
        metrics = propagation_metrics(states, self.scenario.truth, self.scenario.assignments, AgentNetwork(), 2)
        self.assertEqual(metrics["reference_reachable_fields"], 30)
        self.assertEqual(metrics["reference_accuracy_fraction"], "5/6")
        self.assertEqual(metrics["reference_accuracy"], 5/6)

    def test_reachability_gap_decomposes_into_errors_missing_and_correct_guesses(self):
        before = [empty_knowledge() | self.scenario.fragment(i) for i in range(6)]
        after = [empty_knowledge() for _ in range(6)]
        after[0][self.scenario.assignments[0]] = "Wrong"
        metrics = propagation_metrics(after, self.scenario.truth, self.scenario.assignments, AgentNetwork(), 1, before)
        self.assertEqual(metrics["reference_accuracy_fraction"], "1/2")
        self.assertEqual(metrics["reachable_incorrect_fields"], 1)
        self.assertEqual(metrics["reachable_missing_fields"], 17)
        self.assertEqual(metrics["correct_to_incorrect_events"], 1)
        self.assertEqual(metrics["correct_to_missing_events"], 5)
        self.assertEqual(metrics["reference_gap"], (metrics["reachable_incorrect_fields"]
                         + metrics["reachable_missing_fields"] - metrics["outside_reach_correct_fields"]) / 36)
        self.assertEqual(sum(metrics[f"{location}_{outcome}_fields"]
                             for location in ("reachable", "outside_reach")
                             for outcome in ("correct", "incorrect", "missing")), 36)

    def test_correct_guess_outside_reach_is_not_evidence_of_faster_communication(self):
        # Evaluator-only hypothetical state, not a state supplied to any agent.
        perfect = [self.scenario.truth.copy() for _ in range(6)]
        metrics = propagation_metrics(perfect, self.scenario.truth, self.scenario.assignments, AgentNetwork(), 2)
        self.assertEqual(metrics["outside_reach_correct_fields"], 6)
        self.assertEqual(metrics["reference_gap"], -1/6)

    def test_filling_an_unknown_with_a_wrong_value_is_distinct_from_overwriting_a_fact(self):
        before = [empty_knowledge() | self.scenario.fragment(i) for i in range(6)]
        after = [state.copy() for state in before]
        after[0][self.scenario.assignments[1]] = "Wrong"
        metrics = propagation_metrics(after, self.scenario.truth, self.scenario.assignments, AgentNetwork(), 1, before)
        self.assertEqual(metrics["missing_to_incorrect_events"], 1)
        self.assertEqual(metrics["correct_to_incorrect_events"], 0)
        self.assertEqual(metrics["correct_to_missing_events"], 0)

    def test_run_variation_is_separate_from_task_variation(self):
        rows = [{"run": run, "scenario_id": str(task), "condition": condition,
                 "accuracy": 0.5 + (0.1 * run if condition == "evolved" else 0)}
                for run in range(3) for task in range(4) for condition in ("baseline", "evolved")]
        summary = paired_summary(rows)
        self.assertEqual(summary["paired_difference_run_means"]["n"], 3)
        self.assertAlmostEqual(summary["paired_difference_run_means"]["mean"], 0.1)
        self.assertAlmostEqual(summary["paired_difference_run_means"]["sd"], 0.1)
        self.assertEqual(summary["per_run"][0]["baseline_across_scenarios"]["n"], 4)

    def test_summary_reports_wrong_and_missing_rates_separately_by_run(self):
        rows = [{"run": run, "scenario_id": str(task), "condition": condition,
                 "accuracy": 0.5, "incorrect_rate": 0.1 + run * 0.1,
                 "missing_rate": 0.4 - run * 0.1}
                for run in range(3) for task in range(2) for condition in ("baseline", "evolved")]
        metrics = paired_summary(rows)["condition_metrics"]["baseline"]
        self.assertEqual(metrics["incorrect_rate"]["run_means"]["n"], 3)
        self.assertAlmostEqual(metrics["incorrect_rate"]["run_means"]["mean"], 0.2)
        self.assertAlmostEqual(metrics["missing_rate"]["run_means"]["mean"], 0.3)
        self.assertEqual(metrics["incorrect_rate"]["per_run"][0]["n"], 2)

    def test_duplicate_or_unpaired_measurements_are_rejected(self):
        row = {"run": 0, "scenario_id": "test", "condition": "baseline", "accuracy": 0.5}
        for rows in ([row], [row, row]):
            with self.assertRaises(ValueError):
                paired_summary(rows)
