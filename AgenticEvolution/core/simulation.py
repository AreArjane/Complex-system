"""Synchronous dynamics on a fixed graph; the scheduler makes no decisions."""

from copy import deepcopy
from time import perf_counter
import numpy as np
from agents.agent import Agent, Message
from analysis.metrics import propagation_metrics, reconstruction_metrics
from config import Config
from core.network import AgentNetwork
from core.task import Scenario


class Simulation:
    """Deliver old-state messages, stage local decisions, then commit together."""

    def __init__(self, network: AgentNetwork, scenario: Scenario, config: Config,
                 mode: str = "deterministic", llm=None):
        self.network = network.copy()
        self.scenario, self.config, self.mode, self.llm = scenario, config, mode, llm
        self.initialize()

    def initialize(self):
        self.network.validate()
        self.agents = [Agent(i, self.scenario.fragment(i), self.network.get_neighbors(i),
                             self.config, self.mode, self.llm) for i in range(self.config.num_agents)]
        self.iteration = 0
        self.messages = self.message_bytes = self.llm_calls = 0
        self.input_tokens = self.output_tokens = self.token_unknown_calls = 0
        self.elapsed_seconds = 0.0
        self.decisions: list[dict] = []
        self.history: list[dict] = []
        self._record()

    def observe(self):
        # Curriculum: Lectures 2 and 6 use local neighbourhoods and a shared timestep.
        # Read every outgoing message before any agent updates, allowing one hop per round.
        snapshots = [agent.outgoing_message for agent in self.agents]
        for agent in self.agents:
            incoming = [Message(neighbor, snapshots[neighbor])
                        for neighbor in self.network.get_neighbors(agent.agent_id)]
            agent.observe(incoming)
            self.messages += len(incoming)
            self.message_bytes += sum(len(message.content.encode("utf-8")) for message in incoming)

    def update(self) -> dict:
        # Curriculum: Lectures 2 and 6 stage all local decisions before committing them together.
        if self.iteration >= self.config.simulation_rounds:
            raise RuntimeError("Simulation communication budget exhausted")
        started = perf_counter()
        self.observe()                                   # 1. deliver old-state messages
        # External: NumPy SeedSequence combines task, round and agent IDs for matched inference seeds.
        seeds = [int(np.random.SeedSequence([self.scenario.seed, self.iteration, agent.agent_id])
                     .generate_state(1)[0]) for agent in self.agents]
        staged = [agent.decide(seed) for agent, seed in zip(self.agents, seeds)]  # 2. all decide
        for agent, seed, decision in zip(self.agents, seeds, staged):             # 3. all commit
            agent.update(decision)  # validates (act), commits state, prepares next message
            self.llm_calls += decision.llm_calls
            self.input_tokens += decision.input_tokens or 0
            self.output_tokens += decision.output_tokens or 0
            self.token_unknown_calls += int(decision.llm_calls > 0 and (
                decision.input_tokens is None or decision.output_tokens is None))
            self.decisions.append({"iteration": self.iteration + 1, "agent": agent.agent_id,
                                   "seed": seed,
                                   "input_tokens": decision.input_tokens, "output_tokens": decision.output_tokens,
                                   "error": decision.error, "context": deepcopy(decision.context)})
        self.iteration += 1
        self.elapsed_seconds += perf_counter() - started
        self._record()
        return self.history[-1]

    def _record(self):
        """Snapshot S(t): states[i] is K_i(t), memories[i] is M_i(t), for agent i."""
        # Curriculum: Lecture 6 distinguishes individual state from measurements of the full system.
        # External: The evaluator records the project's exact-match and propagation diagnostics.
        states = [agent.knowledge.copy() for agent in self.agents]
        memories = [[snapshot.copy() for snapshot in agent.memory] for agent in self.agents]
        self.history.append({"iteration": self.iteration, "states": states,
                             "memories": memories,
                             **reconstruction_metrics(states, self.scenario.truth),
                             **propagation_metrics(states, self.scenario.truth, self.scenario.assignments,
                                                   self.network, self.iteration,
                                                   self.history[-1]["states"] if self.history else None),
                             "messages": self.messages, "message_bytes": self.message_bytes,
                             "llm_calls": self.llm_calls, "input_tokens": self.input_tokens,
                             "output_tokens": self.output_tokens,
                             "token_unknown_calls": self.token_unknown_calls,
                             "failures": sum(len(agent.failures) for agent in self.agents),
                             "elapsed_seconds": self.elapsed_seconds})

    def run(self) -> dict:
        while self.iteration < self.config.simulation_rounds:
            self.update()
        complete = next((row["iteration"] for row in self.history if row["accuracy"] == 1.0), None)
        return {**self.history[-1], "first_complete_iteration": complete,
                "final_complete": self.history[-1]["accuracy"] == 1.0,
                "scenario_id": self.scenario.scenario_id, "seed": self.scenario.seed,
                "mode": self.mode, "history": self.history, "decisions": self.decisions,
                "network": self.network.measurements(), "edges": self.network.get_edges()}
