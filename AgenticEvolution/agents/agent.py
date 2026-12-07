"""Local observe–decide–act–update harness; no agent sees the answer key."""

from dataclasses import dataclass
import json
from config import Config
from core.task import FIELDS, empty_knowledge, validate_knowledge


@dataclass(frozen=True)
class Message:
    """One bounded transmission from a neighbouring agent."""

    sender: int
    content: str


@dataclass
class Decision:
    """A proposed transition and the measured cost of producing it."""

    knowledge: dict | None
    llm_calls: int = 0
    input_tokens: int | None = 0
    output_tokens: int | None = 0
    error: str | None = None
    context: dict | None = None


def bounded_message(knowledge: dict, config: Config) -> str:
    """Send complete JSON; omit overflowing facts in fixed field order, without truncating values."""
    # External: The project byte-limit rule keeps or omits complete fields in schema order.
    visible = empty_knowledge()
    encode = lambda values: json.dumps({"knowledge": values}, separators=(",", ":"), ensure_ascii=True)
    for field in FIELDS:
        visible[field] = knowledge[field]
        if len(encode(visible).encode("utf-8")) > config.message_size_limit:
            visible[field] = None
    return encode(visible)


class Agent:
    """One private state and memory, transitioned by a local rule or the shared LLM."""

    # Curriculum: Lectures 6 and 9 cover private agent state and the observe–decide–act–update harness.

    def __init__(self, agent_id: int, private_information: dict[str, str],
                 neighbors: list[int], config: Config, mode: str = "deterministic", llm=None):
        if mode not in ("deterministic", "llm"):
            raise ValueError("Agent mode must be deterministic or llm")
        if mode == "llm" and llm is None:
            raise ValueError("LLM mode requires a shared LLM client")
        if len(private_information) != 1 or not set(private_information) <= set(FIELDS):
            raise ValueError("Each agent starts with exactly one field")
        self.agent_id = agent_id
        self.initial_information = private_information.copy()
        self.neighbors = frozenset(neighbors)
        self.config, self.mode, self.llm = config, mode, llm
        self.reset()

    def reset(self):
        self.knowledge = empty_knowledge()
        self.knowledge.update(self.initial_information)
        self.knowledge = validate_knowledge(self.knowledge, self.config.field_size_limit)
        self.memory: list[dict] = []
        self.incoming_messages: list[Message] = []
        self.outgoing_message = bounded_message(self.knowledge, self.config)
        self.failures: list[str] = []

    def observe(self, messages: list[Message]):
        """OBSERVE: receive this round's neighbour messages (rejects non-neighbours)."""
        for message in messages:
            if message.sender not in self.neighbors:
                raise ValueError("An agent cannot observe a non-neighbour")
            if len(message.content.encode("utf-8")) > self.config.message_size_limit:
                raise ValueError("Message exceeds communication limit")
            validate_knowledge(json.loads(message.content)["knowledge"], self.config.field_size_limit)
        self.incoming_messages = list(messages)

    def decide(self, seed: int = 0) -> Decision:
        """DECIDE: propose new knowledge, via the shared LLM or the reference rule."""
        if self.mode == "llm":
            context = {"current_knowledge": self.knowledge.copy(),
                       "recent_messages": [{"sender": message.sender,
                                            **json.loads(message.content)}
                                           for message in self.incoming_messages],
                       "private_memory": [state.copy() for state in self.memory]}
            decision = self.llm.complete(context, seed)
            decision.context = context
            return decision
        # External: The deterministic reference uses a project-specific merge rule.
        # Keep existing values and fill unknown fields in ascending sender order.
        knowledge = self.knowledge.copy()
        for message in sorted(self.incoming_messages, key=lambda item: item.sender):
            for field, value in json.loads(message.content)["knowledge"].items():
                if knowledge[field] is None and value is not None:
                    knowledge[field] = value
        return Decision(knowledge)

    def act(self, decision: Decision) -> Decision:
        """ACT: validate the proposal's structure without correcting its factual content."""
        if decision.error is None:
            try:
                decision.knowledge = validate_knowledge(decision.knowledge, self.config.field_size_limit)
            except (ValueError, TypeError) as error:
                decision.error = f"schema: {error}"
        return decision

    def update(self, action: Decision):
        """UPDATE: commit a valid proposal (else keep old state) and prepare the next message.

        CONTINUE/STOP is not an agent choice: the scheduler runs a fixed number of rounds,
        so both conditions always spend the same communication budget."""
        action = self.act(action)
        if action.error is not None:
            self.failures.append(action.error)
        else:
            # External: The project keeps a bounded list of earlier valid knowledge snapshots.
            if self.config.memory_limit:
                self.memory.append(self.knowledge.copy())
                self.memory = self.memory[-self.config.memory_limit:]
            self.knowledge = action.knowledge.copy()
        self.outgoing_message = bounded_message(self.knowledge, self.config)
