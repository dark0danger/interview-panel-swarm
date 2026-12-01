"""Build and run the swarm."""

from __future__ import annotations

from typing import Any, Dict, List

from langgraph_swarm import create_swarm

from interview_panel.agents import build_agents
from interview_panel.models import build_model
from interview_panel.prompts import ENTRY_AGENT, format_packet


def build_swarm(model: Any = None, packet: str = "", *, provider: str | None = None, entry_agent: str = ENTRY_AGENT):
    """Compile the swarm graph: every agent can route to every other one it may hand off to."""
    model = model if model is not None else build_model(provider)
    agents = build_agents(model, packet)
    ordered = [agents[entry_agent]] + [agent for name, agent in agents.items() if name != entry_agent]
    return create_swarm(ordered, default_active_agent=entry_agent).compile()


def handoff_path(messages: List[Any], entry_agent: str = ENTRY_AGENT) -> List[str]:
    """Read the handoff trail out of the message list, entry agent first."""
    path = [entry_agent]
    for message in messages:
        for call in getattr(message, "tool_calls", None) or []:
            name = str(call.get("name", ""))
            if name.startswith("transfer_to_"):
                path.append(name[len("transfer_to_") :])
    return path


def agent_reports(messages: List[Any], entry_agent: str = ENTRY_AGENT) -> List[Dict[str, str]]:
    """Pair each written report with the agent that wrote it."""
    reports: List[Dict[str, str]] = []
    current = entry_agent
    for message in messages:
        content = getattr(message, "content", "")
        text = content if isinstance(content, str) else ""
        if getattr(message, "type", "") == "ai" and text.strip():
            reports.append({"agent": current, "content": text.strip()})
        for call in getattr(message, "tool_calls", None) or []:
            name = str(call.get("name", ""))
            if name.startswith("transfer_to_"):
                current = name[len("transfer_to_") :]
    return reports


def run_panel(
    cv_text: str,
    jd_text: str,
    *,
    model: Any = None,
    provider: str | None = None,
    recursion_limit: int = 80,
) -> Dict[str, Any]:
    """Run one panel over a CV and a job description and return the trace."""
    packet = format_packet(cv_text, jd_text)
    swarm = build_swarm(model=model, packet=packet, provider=provider)
    result = swarm.invoke(
        {"messages": [{"role": "user", "content": packet}]},
        config={"recursion_limit": recursion_limit},
    )
    messages = result["messages"]
    reports = agent_reports(messages)
    return {
        "messages": messages,
        "handoff_path": handoff_path(messages),
        "reports": reports,
        "debrief": reports[-1]["content"] if reports else "",
        "debrief_author": reports[-1]["agent"] if reports else "",
    }

