from copy import deepcopy
import csv
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
import networkx as nx
import numpy as np
from agents.agent import Decision
from analysis.audit import validate_simulation
from analysis.experiment import trajectory_rows, write_csv
from config import Config
from core.network import AgentNetwork
from core.simulation import Simulation
from core.task import generate_scenarios


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.scenario = generate_scenarios(1, 42, "test")[0]

    def test_initial_fragments_are_unique_and_truth_is_not_on_agents(self):
        simulation = Simulation(AgentNetwork(), self.scenario, Config())
        seen = []
        for agent in simulation.agents:
            known = [field for field, value in agent.knowledge.items() if value is not None]
            self.assertEqual(len(known), 1)
            seen.extend(known)
            self.assertFalse(hasattr(agent, "scenario"))
            self.assertFalse(hasattr(agent, "truth"))
        self.assertEqual(set(seen), set(self.scenario.truth))

    def test_synchronous_propagation_matches_graph_distance(self):
        simulation = Simulation(AgentNetwork(), self.scenario, Config(simulation_rounds=3))
        result = simulation.run()
        np.testing.assert_allclose([step["accuracy"] for step in result["history"]], [1/6, 3/6, 5/6, 1])
        for step in result["history"]:
            for i, state in enumerate(step["states"]):
                for j, field in enumerate(self.scenario.assignments):
                    reached = nx.shortest_path_length(simulation.network.graph, i, j) <= step["iteration"]
                    self.assertEqual(state[field] is not None, reached)
        self.assertEqual(result["first_complete_iteration"], 3)

    def test_reference_prediction_matches_deterministic_runs_on_rewired_graphs(self):
        rng = np.random.default_rng(7)
        graph = AgentNetwork()
        for _ in range(6):
            result = Simulation(graph, self.scenario, Config()).run()
            for step in result["history"]:
                self.assertEqual(step["accuracy"], step["reference_accuracy"])
                self.assertEqual(step["reference_gap"], 0)
                self.assertEqual(step["correct_to_incorrect_events"], 0)
            graph = graph.rewire(rng)

    def test_agents_change_knowledge_on_a_fixed_graph(self):
        simulation = Simulation(AgentNetwork(), self.scenario, Config())
        edges = simulation.network.get_edges()
        matrix = simulation.network.adjacency_matrix.copy()
        result = simulation.run()
        self.assertEqual(simulation.network.get_edges(), edges)
        np.testing.assert_array_equal(simulation.network.adjacency_matrix, matrix)
        self.assertNotEqual(result["history"][0]["states"], result["history"][-1]["states"])

    def test_baseline_and_mutant_obey_same_budgets_in_both_modes(self):
        config = Config()
        client = Mock()
        client.complete.side_effect = lambda context, seed: Decision(context["current_knowledge"], 1, 10, 10)
        for graph in (AgentNetwork(), AgentNetwork().rewire(np.random.default_rng(5))):
            for mode in ("deterministic", "llm"):
                result = Simulation(graph, self.scenario, config, mode, client).run()
                self.assertEqual(result["messages"], 24)
                self.assertEqual(result["llm_calls"], 12 if mode == "llm" else 0)
                self.assertLessEqual(result["message_bytes"], 24 * config.message_size_limit)

    def test_simulation_reset_and_budget_stop(self):
        simulation = Simulation(AgentNetwork(), self.scenario, Config())
        result = simulation.run()
        self.assertIsNone(result["first_complete_iteration"])
        with self.assertRaises(RuntimeError):
            simulation.update()
        simulation.initialize()
        self.assertEqual((simulation.iteration, simulation.messages, simulation.llm_calls), (0, 0, 0))
        self.assertTrue(all(not agent.memory and not agent.incoming_messages for agent in simulation.agents))

    def test_paired_inference_seeds_are_topology_independent(self):
        client = Mock()
        client.complete.side_effect = lambda context, seed: Decision(context["current_knowledge"], 1, 1, 1)
        seeds = []
        for graph in (AgentNetwork(), AgentNetwork().rewire(np.random.default_rng(1))):
            Simulation(graph, self.scenario, Config(), "llm", client).run()
            seeds.append([call.args[1] for call in client.complete.call_args_list[-12:]])
        self.assertEqual(seeds[0], seeds[1])

    def test_llm_context_contains_only_own_and_neighbor_information(self):
        client = Mock()
        client.complete.side_effect = lambda context, seed: Decision(context["current_knowledge"], 1, 1, 1)
        network = AgentNetwork()
        Simulation(network, self.scenario, Config(), "llm", client).update()
        for agent_id, call in enumerate(client.complete.call_args_list):
            context = call.args[0]
            self.assertEqual(context["private_memory"], [])
            self.assertEqual({message["sender"] for message in context["recent_messages"]},
                             set(network.get_neighbors(agent_id)))
            visible = [context["current_knowledge"], *[message["knowledge"] for message in context["recent_messages"]]]
            allowed = {self.scenario.assignments[i] for i in [agent_id, *network.get_neighbors(agent_id)]}
            observed = {field for knowledge in visible for field, value in knowledge.items() if value is not None}
            self.assertEqual(observed, allowed)

    def test_memory_history_is_complete_and_does_not_alias_agents(self):
        simulation = Simulation(AgentNetwork(), self.scenario, Config())
        self.assertEqual(simulation.history[0]["memories"], [[] for _ in range(6)])
        simulation.update()
        recorded = simulation.history[1]["memories"][0][0].copy()
        self.assertEqual(recorded, simulation.history[0]["states"][0])
        simulation.agents[0].memory[0]["destination"] = "changed"
        self.assertEqual(simulation.history[1]["memories"][0][0], recorded)
        simulation.initialize()
        self.assertEqual(simulation.history[0]["memories"], [[] for _ in range(6)])

    def test_exported_global_state_reconstructs_the_second_llm_decision(self):
        client = Mock()
        client.complete.side_effect = lambda context, seed: Decision(
            context["current_knowledge"] | {"destination": "Bergen"}, 1, 1, 1)
        config = Config()
        result = Simulation(AgentNetwork(), self.scenario, config, "llm", client).run()
        validate_simulation(result, self.scenario, config)
        for agent in range(6):
            actual_context = client.complete.call_args_list[6 + agent].args[0]
            self.assertEqual(actual_context["current_knowledge"], result["history"][1]["states"][agent])
            self.assertEqual(actual_context["private_memory"], result["history"][1]["memories"][agent])
            self.assertEqual(actual_context["private_memory"], [result["history"][0]["states"][agent]])
            self.assertEqual(result["decisions"][6 + agent]["context"], actual_context)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trajectories.csv"
            write_csv(path, trajectory_rows(result, 0, "baseline"))
            with path.open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows), 3)
            self.assertEqual(json.loads(rows[0]["memories"]), [[] for _ in range(6)])
            self.assertEqual(json.loads(rows[0]["decision_contexts"]), [])
            self.assertEqual(json.loads(rows[1]["states"]), result["history"][1]["states"])
            self.assertEqual(json.loads(rows[1]["memories"]), result["history"][1]["memories"])
            contexts = json.loads(rows[2]["decision_contexts"])
            self.assertEqual([row["agent"] for row in contexts], list(range(6)))
            for row in contexts:
                self.assertEqual(row["context"], client.complete.call_args_list[6 + row["agent"]].args[0])

    def test_failed_llm_decisions_preserve_logged_memory(self):
        client = Mock()
        client.complete.side_effect = lambda context, seed: Decision(None, 1, 0, 0, "test failure")
        result = Simulation(AgentNetwork(), self.scenario, Config(), "llm", client).run()
        self.assertTrue(all(step["memories"] == [[] for _ in range(6)] for step in result["history"]))
        self.assertTrue(all(row["context"]["private_memory"] == [] for row in result["decisions"]))
        validate_simulation(result, self.scenario, Config())

    def test_audit_rejects_corrupted_memory_or_decision_context(self):
        client = Mock()
        client.complete.side_effect = lambda context, seed: Decision(context["current_knowledge"], 1, 1, 1)
        result = Simulation(AgentNetwork(), self.scenario, Config(), "llm", client).run()
        corrupted = deepcopy(result)
        corrupted["history"][1]["memories"][0][0]["destination"] = "Changed"
        with self.assertRaisesRegex(ValueError, "memory transition"):
            validate_simulation(corrupted, self.scenario, Config())
        corrupted = deepcopy(result)
        corrupted["decisions"][6]["context"]["private_memory"] = []
        with self.assertRaisesRegex(ValueError, "decision context"):
            validate_simulation(corrupted, self.scenario, Config())
