import json
import os
import unittest
from unittest.mock import patch
from agents.agent import Agent, Decision, Message, bounded_message
from agents.llm import LLMClient
from config import Config
from core.task import empty_knowledge


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.config = Config()
        self.agent = Agent(0, {"destination": "Oslo"}, [1, 5], self.config)

    def test_private_memories_and_initial_values_are_independent(self):
        other = Agent(1, {"transport": "Train"}, [0, 2], self.config)
        self.agent.update(Decision(self.agent.knowledge.copy()))
        self.agent.memory[0]["destination"] = "Bergen"
        self.assertEqual(other.memory, [])
        self.assertEqual(self.agent.knowledge["destination"], "Oslo")
        self.assertIsNone(other.knowledge["destination"])

    def test_non_neighbor_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-neighbour"):
            self.agent.observe([Message(3, bounded_message(empty_knowledge(), self.config))])

    def test_failure_preserves_previous_state(self):
        before = self.agent.knowledge.copy()
        for decision in [Decision(None, error="timeout"), Decision({"destination": ["Oslo", "Bergen"]})]:
            self.agent.update(decision)
            self.assertEqual(self.agent.knowledge, before)
        self.assertEqual(len(self.agent.failures), 2)

    def test_schema_valid_wrong_fact_is_not_corrected(self):
        wrong = self.agent.knowledge | {"destination": "Wrong"}
        self.agent.update(Decision(wrong))
        self.assertEqual(self.agent.knowledge["destination"], "Wrong")

    def test_reset_clears_state_memory_messages_and_failures(self):
        self.agent.update(Decision(self.agent.knowledge | {"transport": "Train"}))
        self.agent.failures.append("failure")
        self.agent.reset()
        self.assertEqual(self.agent.memory, [])
        self.assertEqual(self.agent.incoming_messages, [])
        self.assertEqual(self.agent.failures, [])
        self.assertIsNone(self.agent.knowledge["transport"])

    def test_llm_transition_is_not_a_deterministic_merge(self):
        client = unittest.mock.Mock()
        client.complete.return_value = Decision(empty_knowledge(), llm_calls=1)
        agent = Agent(0, {"destination": "Oslo"}, [1], self.config, "llm", client)
        agent.update(agent.decide(10))
        self.assertIsNone(agent.knowledge["destination"])
        context, seed = client.complete.call_args.args
        self.assertEqual(seed, 10)
        self.assertEqual(set(context), {"current_knowledge", "recent_messages", "private_memory"})
        self.assertEqual(sum(value is not None for value in context["current_knowledge"].values()), 1)

    def test_message_cap_is_bytes_and_json_remains_valid(self):
        config = Config(message_size_limit=160)
        content = bounded_message({field: "ø" * 64 for field in empty_knowledge()}, config)
        self.assertLessEqual(len(content.encode("utf-8")), 160)
        self.assertEqual(set(json.loads(content)["knowledge"]), set(empty_knowledge()))


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.client = LLMClient(Config())

    def test_malformed_json_duplicate_keys_and_schema_are_failures(self):
        for content in ["invalid", '{"knowledge":{},"knowledge":{}}',
                        json.dumps({"knowledge": empty_knowledge() | {"platform": ["4", "5"]}})]:
            with self.subTest(content=content), patch.object(self.client, "_request", return_value={
                "done": True, "message": {"content": content}, "prompt_eval_count": 7, "eval_count": 5}):
                decision = self.client.complete({}, 42)
                self.assertIsNotNone(decision.error)
                self.assertIsNone(decision.knowledge)
                self.assertEqual((decision.llm_calls, decision.input_tokens, decision.output_tokens), (1, 7, 5))

    def test_timeout_records_unknown_tokens_and_one_attempt(self):
        with patch.object(self.client, "_request", side_effect=TimeoutError("timeout")) as request:
            decision = self.client.complete({}, 42)
        self.assertEqual(request.call_count, 1)
        self.assertEqual(decision.llm_calls, 1)
        self.assertIsNone(decision.input_tokens)
        self.assertIsNotNone(decision.error)

    def test_invalid_response_envelope_is_a_recorded_failure(self):
        for response in (None, [], "invalid", {"done": True, "message": None}):
            with self.subTest(response=response), patch.object(self.client, "_request", return_value=response):
                decision = self.client.complete({}, 42)
                self.assertIsNotNone(decision.error)
                self.assertEqual(decision.llm_calls, 1)

    def test_truncated_response_is_rejected_even_if_json_is_valid(self):
        with patch.object(self.client, "_request", return_value={"done": True, "done_reason": "length",
                "message": {"content": json.dumps({"knowledge": empty_knowledge()})},
                "prompt_eval_count": 8, "eval_count": 256}):
            decision = self.client.complete({}, 42)
        self.assertIsNotNone(decision.error)
        self.assertEqual(decision.output_tokens, 256)

    def test_payload_is_stateless_fixed_and_bounded(self):
        with patch.object(self.client, "_request", return_value={"done": True, "message": {
            "content": json.dumps({"knowledge": empty_knowledge()})}}) as request:
            decision = self.client.complete({"current_knowledge": empty_knowledge()}, 17)
        payload = request.call_args.args[1]
        self.assertIsNone(decision.error)
        self.assertEqual(payload["options"]["seed"], 17)
        self.assertEqual(payload["options"]["num_predict"], 256)
        self.assertEqual(len(payload["messages"]), 2)
        self.assertFalse(payload["stream"])


@unittest.skipUnless(os.environ.get("OLLAMA_INTEGRATION") == "1", "Set OLLAMA_INTEGRATION=1 for actual local inference")
class OllamaIntegrationTests(unittest.TestCase):
    def test_actual_local_model_returns_a_structured_transition(self):
        config = Config()
        client = LLMClient(config)
        self.assertIn("model", client.metadata())
        agent = Agent(0, {"destination": "Oslo"}, [1, 5], config, "llm", client)
        decision = agent.decide(42)
        self.assertIsNone(decision.error, decision.error)
        self.assertEqual(decision.llm_calls, 1)
        self.assertGreater(decision.output_tokens, 0)
