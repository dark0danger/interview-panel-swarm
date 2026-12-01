"""Model providers for the panel swarm.

Three providers, selected with ``--provider`` or ``PANEL_PROVIDER``:

``ollama``
    A local model through Ollama. This is the default, and it is how the
    reference lab runs (``qwen2.5:3b``, temperature 0.4).
``openai``
    Any OpenAI-compatible endpoint: OpenAI, Groq, Together, vLLM, ...
    Set ``OPENAI_API_KEY`` and, if needed, ``OPENAI_BASE_URL``.
``scripted``
    A deterministic stand-in that replays a canned panel. It is a test double
    for the tests, CI and the offline demo. It is not a language model.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Sequence

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, SystemMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import Field

DEFAULT_OLLAMA_MODEL = "qwen2.5:3b"
ROLE_MARKER = "Agent role:"


class ScriptedChatModel(BaseChatModel):
    """Replays a canned panel, one scripted line per agent turn.

    Every agent's system prompt starts with a line such as
    ``Agent role: screener``. The scripted model reads that marker, looks up the
    role's script and returns the next line: a report, a handoff tool call, or
    both. If a script asks for a handoff the agent has no tool for, it raises,
    so the tests check the handoff wiring and not just the prose.
    """

    scripts: Dict[str, List[Dict[str, Any]]]
    tool_names: List[str] = Field(default_factory=list)
    turns: Dict[str, int] = Field(default_factory=dict)

    @property
    def _llm_type(self) -> str:
        return "panel-scripted"

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> "ScriptedChatModel":
        names: List[str] = []
        for tool in tools:
            name = getattr(tool, "name", None)
            if name is None and isinstance(tool, dict):
                name = tool.get("name")
            if name:
                names.append(str(name))
        return self.model_copy(update={"tool_names": names})

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Sequence[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        role = self._role(messages)
        script = self.scripts.get(role)
        if script is None:
            raise ValueError(
                f"No script for agent role {role!r}. Known roles: {sorted(self.scripts)}"
            )
        turn = self.turns.get(role, 0)
        self.turns[role] = turn + 1
        step = script[turn] if turn < len(script) else {"content": f"({role} has nothing to add.)"}

        tool_calls: List[Dict[str, Any]] = []
        target = step.get("handoff")
        if target:
            name = f"transfer_to_{target}"
            if name not in self.tool_names:
                raise ValueError(
                    f"Scripted handoff {role} -> {target} is not allowed: {role} has no {name} tool."
                )
            tool_calls = [
                {"name": name, "args": {}, "id": f"call_{role}_{turn}", "type": "tool_call"}
            ]

        message = AIMessage(content=step.get("content", ""), tool_calls=tool_calls)
        return ChatResult(generations=[ChatGeneration(message=message)])

    @staticmethod
    def _role(messages: Sequence[BaseMessage]) -> str:
        for message in messages:
            if isinstance(message, SystemMessage):
                for line in str(message.content).splitlines():
                    if line.strip().startswith(ROLE_MARKER):
                        return line.split(ROLE_MARKER, 1)[1].strip()
        raise ValueError("No 'Agent role:' marker found in the system prompt.")


def build_model(provider: str | None = None, *, temperature: float = 0.4) -> BaseChatModel:
    """Return a chat model for the requested provider."""
    provider = (provider or os.getenv("PANEL_PROVIDER") or "ollama").strip().lower()

    if provider in ("scripted", "demo", "offline"):
        from interview_panel.scripted import DEMO_SCRIPT

        return ScriptedChatModel(scripts=DEMO_SCRIPT)

    if provider == "ollama":
        try:
            from langchain_ollama import ChatOllama
        except ImportError as exc:  # pragma: no cover - depends on the environment
            raise SystemExit(
                "Provider 'ollama' needs langchain-ollama: pip install langchain-ollama"
            ) from exc
        return ChatOllama(
            model=os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL),
            temperature=temperature,
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        )

    if provider in ("openai", "groq", "compatible"):
        try:
            from langchain_openai import ChatOpenAI
        except ImportError as exc:  # pragma: no cover - depends on the environment
            raise SystemExit(
                "Provider 'openai' needs langchain-openai: pip install langchain-openai"
            ) from exc
        default_model = "llama-3.3-70b-versatile" if provider == "groq" else "gpt-4o-mini"
        default_base = "https://api.groq.com/openai/v1" if provider == "groq" else None
        base_url = os.getenv("OPENAI_BASE_URL", default_base)
        return ChatOpenAI(
            model=os.getenv("PANEL_MODEL", default_model),
            temperature=temperature,
            **({"base_url": base_url} if base_url else {}),
        )

    raise SystemExit(
        f"Unknown provider {provider!r}. Use one of: ollama, openai, groq, compatible, scripted."
    )

