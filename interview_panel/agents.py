"""Wire the five panel members into handoff-carrying agents."""

from __future__ import annotations

from typing import Any, Dict, List

from langchain_core.language_models.chat_models import BaseChatModel
from langgraph.prebuilt import create_react_agent
from langgraph_swarm import create_handoff_tool

from interview_panel.prompts import AGENTS, ENTRY_AGENT, TITLES, AgentSpec, system_prompt


def handoff_tools(spec: AgentSpec) -> List[Any]:
    """One handoff tool per colleague this agent may pass the panel to."""
    tools = []
    for target in spec.hands_off_to:
        tools.append(
            create_handoff_tool(
                agent_name=target,
                name=f"transfer_to_{target}",
                description=(
                    f"Hand the interview to the {TITLES[target]} when the packet needs that "
                    f"expertise next. Control moves immediately; write your report before you call it."
                ),
            )
        )
    return tools


def build_agent(spec: AgentSpec, model: BaseChatModel, packet: str):
    """Build one compiled ReAct agent with its handoff tools."""
    return create_react_agent(
        model,
        handoff_tools(spec),
        prompt=system_prompt(spec, packet),
        name=spec.name,
    )


def build_agents(model: BaseChatModel, packet: str) -> Dict[str, Any]:
    return {spec.name: build_agent(spec, model, packet) for spec in AGENTS}


__all__ = ["build_agent", "build_agents", "handoff_tools", "AGENTS", "ENTRY_AGENT"]

