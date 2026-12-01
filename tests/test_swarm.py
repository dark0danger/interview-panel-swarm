"""The swarm has to route, and the routing has to be real."""

from __future__ import annotations

import pytest
from langchain_core.messages import SystemMessage

from interview_panel.graph import run_panel
from interview_panel.models import ScriptedChatModel
from interview_panel.prompts import AGENTS, ENTRY_AGENT, TITLES, format_packet, system_prompt
from interview_panel.scripted import DEMO_SCRIPT

CV = "CANDIDATE: Test Candidate. 6 years backend, 3 in payments, Kafka in production."
JD = "ROLE: Senior Backend Engineer. 5+ years, on-call rotation, Python, Postgres, Kafka."

EXPECTED_PATH = ["panel_lead", "screener", "technical", "pressure", "comp", "panel_lead"]


@pytest.fixture(scope="module")
def run():
    return run_panel(CV, JD, provider="scripted")


def test_specialists_hand_the_panel_to_each_other(run):
    assert run["handoff_path"] == EXPECTED_PATH


def test_every_panel_member_spoke(run):
    speakers = [report["agent"] for report in run["reports"]]
    assert set(speakers) == {spec.name for spec in AGENTS}
    assert len(speakers) == len(run["reports"])


def test_panel_lead_closes_with_the_debrief(run):
    assert run["debrief_author"] == ENTRY_AGENT
    for heading in (
        "HIRE SIGNAL",
        "STRENGTHS",
        "RISKS",
        "QUESTIONS TO ASK",
        "OFFER AND LEVEL",
        "NEXT STEP",
    ):
        assert heading in run["debrief"]


def test_handoff_topology_is_a_swarm_not_a_pipeline():
    graph = {spec.name: set(spec.hands_off_to) for spec in AGENTS}
    for name, targets in graph.items():
        assert targets, f"{name} cannot hand off, so it is not part of the swarm"
    reachable = {ENTRY_AGENT}
    frontier = [ENTRY_AGENT]
    while frontier:
        for target in graph[frontier.pop()]:
            if target not in reachable:
                reachable.add(target)
                frontier.append(target)
    assert reachable == set(graph)


def test_specialists_do_not_hand_off_to_themselves():
    for spec in AGENTS:
        assert spec.name not in spec.hands_off_to


def test_scripted_handoff_outside_the_topology_is_rejected():
    model = ScriptedChatModel(scripts={"screener": [{"content": "x", "handoff": "nobody"}]})
    bound = model.bind_tools([])
    with pytest.raises(ValueError, match="not allowed"):
        bound.invoke([SystemMessage(content="Agent role: screener\n\nhello")])


def test_system_prompt_carries_the_role_marker_and_handoffs():
    for spec in AGENTS:
        prompt = system_prompt(spec, format_packet(CV, JD))
        assert prompt.startswith(f"Agent role: {spec.name}")
        for target in spec.hands_off_to:
            assert f"transfer_to_{target}" in prompt
        assert TITLES[spec.name] in prompt


def test_demo_script_only_uses_allowed_handoffs():
    topology = {spec.name: set(spec.hands_off_to) for spec in AGENTS}
    for role, steps in DEMO_SCRIPT.items():
        for step in steps:
            target = step.get("handoff")
            if target:
                assert target in topology[role], f"{role} cannot hand off to {target}"

