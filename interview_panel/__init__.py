"""Interview Panel: a multi-agent swarm that runs a job-interview panel.

The panel is a swarm, not a supervisor pipeline: every specialist carries
handoff tools and can pass the interview to another specialist directly.
"""

from interview_panel.agents import AGENTS, ENTRY_AGENT
from interview_panel.graph import build_swarm, run_panel
from interview_panel.models import build_model

__all__ = ["AGENTS", "ENTRY_AGENT", "build_model", "build_swarm", "run_panel"]
__version__ = "0.1.0"

