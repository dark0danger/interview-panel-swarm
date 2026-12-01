<div align="center">

# 🎬 The Interview Panel

**A five-agent swarm that runs a job interview. The specialists hand the interview to each other, and the Panel Lead writes the debrief.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&labelColor=141C33)
![Framework](https://img.shields.io/badge/Framework-LangGraph%20Swarm-4FD1C5?style=flat-square&labelColor=141C33)
![Model](https://img.shields.io/badge/Model-qwen2.5%3A3b%20on%20Ollama-F5B942?style=flat-square&labelColor=141C33)
![Agents](https://img.shields.io/badge/Agents-5-A78BFA?style=flat-square&labelColor=141C33)
![API key](https://img.shields.io/badge/API%20key-Optional-F472B6?style=flat-square&labelColor=141C33)
![Tests](https://img.shields.io/badge/tests-11%20passing-3DDC97?style=flat-square&labelColor=141C33)

</div>

Give it a CV and a job description. The panel reads the packet the way a real hiring loop would: a recruiter checks fit and seniority, a technical interviewer probes the claims behind the bullet points, a pressure tester goes after the thin parts, and a comp specialist works out the level and the number. The Panel Lead opens the panel, decides who should speak next, and closes it with a hire signal, the risks, the questions to ask next and the offer guidance.

There is no supervisor deciding every step. Every panel member holds handoff tools and passes the interview straight to the colleague whose expertise the packet needs next.

## How a panel runs

```mermaid
flowchart LR
    P["🎬 Panel Lead<br/>frames the panel,<br/>writes the debrief"]
    S["🧭 Screener<br/>fit, seniority, gaps"]
    T["🛠️ Technical Interviewer<br/>depth behind the claims"]
    R["🧨 Pressure Tester<br/>thin claims, contradictions"]
    C["💰 Comp and Offer<br/>level, band, negotiation"]

    P --> S
    S --> T
    T --> R
    R --> C
    C --> P

    S -.-> R
    T -.-> C
    R -.-> T
    C -.-> S
    P -.-> T
    P -.-> R
    P -.-> C
```

Solid lines are the run in the sample below. Dotted lines are the other handoffs each agent is allowed to make: the path is chosen at run time from the packet, not hard-coded.

## The swarm

| Agent | Role | Can hand off to |
|---|---|---|
| 🎬 **Panel Lead** (entry) | Frames what the packet has to prove, routes to specialists, writes the final debrief | Screener, Technical, Pressure, Comp |
| 🧭 **Screener** | Recruiter read: years against the must-haves, seniority against the level, the gaps that decide the screen | Technical, Pressure, Panel Lead |
| 🛠️ **Technical Interviewer** | Turns each CV claim into the questions that separate real depth from a project the candidate sat near | Pressure, Comp, Panel Lead |
| 🧨 **Pressure Tester** | Finds the claims that are impressive on the surface and thin underneath, plus the follow-ups that make a vague answer impossible | Technical, Comp, Panel Lead |
| 💰 **Comp and Offer** | Level the packet supports, the range to open at, the walk-away, and how to handle a competing offer | Panel Lead, Screener |

Two rules keep the swarm honest:

- **Specialists never talk to each other outside the handoff.** A handoff carries the report the agent just wrote, and control moves at once.
- **Only the Panel Lead closes.** When a specialist hands the panel back, the Lead either routes it on or writes the debrief.

## What you get back

| Section | What it covers |
|---|---|
| Hire signal | Strong hire / Hire / Lean hire / No hire, with one sentence on why |
| Strengths | Three claims the panel actually saw in the packet |
| Risks | What is unproven, what the packet contradicts, what would fail in the first six months |
| Questions to ask | The sharpest follow-ups for the next round |
| Offer and level | Level, opening range, walk-away, and how to run the number conversation |
| Next step | The single next action for the hiring manager |

## Quick start

### 1. No model, no key: run the bundled panel

```bash
git clone https://github.com/dark0danger/interview-panel-swarm
cd interview-panel-swarm
pip install -r requirements.txt

python -m interview_panel --demo            # the debrief
python -m interview_panel --demo --trace    # every panel member's report
```

`--demo` uses the `scripted` provider: a deterministic stand-in that replays the bundled panel for the bundled packet. It is a test double, not a language model, and it exists so the swarm can be run, tested and reviewed on any machine in seconds. For a real panel on your own packet, use a real model below.

### 2. A local model with Ollama

```bash
# terminal 1
ollama serve
ollama pull qwen2.5:3b

# terminal 2
python -m interview_panel --cv examples/cv_amira.txt --jd examples/jd_senior_backend.txt --trace
```

Ollama is the default provider. `OLLAMA_MODEL` and `OLLAMA_BASE_URL` override the model and the endpoint.

### 3. Any OpenAI-compatible endpoint

```bash
pip install langchain-openai
export OPENAI_API_KEY=...
export OPENAI_BASE_URL=...          # optional, for Groq, Together, vLLM, ...
python -m interview_panel --provider openai --cv my_cv.txt --jd my_jd.txt
```

Groq has its own shortcut: `--provider groq` with `OPENAI_API_KEY` set.

### In Colab

Open `interview_panel_swarm.ipynb` in Colab and run the cells. It clones this repo, installs the requirements, pulls `qwen2.5:3b` through Ollama and runs the panel.

## Usage

```bash
python -m interview_panel --cv CV.txt --jd JD.txt [--provider ollama|openai|groq|scripted] [--trace] [--json] [--out debrief.md]
```

From Python:

```python
from interview_panel import run_panel

result = run_panel(cv_text, jd_text, provider="ollama")

print(" -> ".join(result["handoff_path"]))
print(result["debrief"])
```

`run_panel` returns the message list, the handoff path, each panel member's report, and the debrief with its author.

## Sample run

```
$ python -m interview_panel --demo

Interview Panel - 5-agent swarm
provider: scripted (deterministic replay of the bundled panel, no model)
packet:   examples/cv_amira.txt + examples/jd_senior_backend.txt

handoffs: panel_lead -> screener -> technical -> pressure -> comp -> panel_lead

DEBRIEF (Panel Lead)
HIRE SIGNAL: Lean hire. The payments and reconciliation match is unusually exact for this
role; the seniority and on-call bar is not met on paper.

STRENGTHS
- Ran a ledger reconciliation service at 1.2M transactions/day in Python and Postgres, which
  is the core of this job.
- Put Kafka between the payments API and the ledger and cut reconciliation lag from 6 hours
  to 4 minutes.
- Led a three-person squad through a merchant payout rewrite in 9 weeks, so there is some
  delivery ownership, not only tickets.

RISKS
- Four years against a 5+ year, IC4 bar. The panel reads strong mid-level today.
- No formal on-call rotation in a payments team, while this role pages one week in six.
- The 1.2M/day figure is average load. Nothing in the packet shows peak traffic, replay,
  backpressure or multi-region behaviour, which is what 5-10M/day needs.

QUESTIONS TO ASK
- Walk through the night the ledger broke. Who was paged, what did you change?
- What was the 4 minutes measured from, and what happens to it at 10M/day?
- What did you own in the payout rewrite versus what the squad owned?

OFFER AND LEVEL
- Level: senior only if the technical round lands; otherwise mid-level with a payments
  specialism. Do not open at IC4 on this packet.
- Numbers: 18,000 EGP/month today, expectation written as "market rate for senior backend in
  Cairo or remote EU". Those are two different bands, so pin down which one she means before
  any offer is discussed.
- Open at the bottom of the agreed level's band, hold the walk-away at the top of the
  mid-level band, and do not counter a local bank offer with an EU band.

NEXT STEP: book the technical deep dive with the on-call scenario as the first question, and
ask her to confirm the remote-EU or Cairo expectation in writing before the panel meets again.
```

The `--trace` run prints all six reports in order, so you can watch the handoffs as they happen.

## Why a swarm and not a supervisor

A supervisor pipeline runs the same agents in the same order every time. This panel routes on what the packet needs:

- The Screener can skip the technical round and hand a thin packet back to the Lead.
- The Technical Interviewer hands straight to Comp when the CV clears the bar, without a review step in between.
- The Pressure Tester can send the panel back to Technical for a second question set.
- The Panel Lead decides after every report whether the panel is done.

The handoff graph is data (`hands_off_to` in `interview_panel/prompts.py`), so the topology can be changed without touching the graph code.

## Project structure

```
.
├── interview_panel/
│   ├── prompts.py        # the five roles, the packet format and the system prompts
│   ├── agents.py         # one ReAct agent per role, with its handoff tools
│   ├── graph.py          # create_swarm(...).compile() and the run trace
│   ├── models.py         # providers: ollama, openai-compatible, scripted
│   ├── scripted.py       # the canned panel the scripted provider replays
│   ├── cli.py            # python -m interview_panel
│   └── __main__.py
├── examples/
│   ├── cv_amira.txt
│   └── jd_senior_backend.txt
├── tests/
│   ├── test_swarm.py     # routing, topology, prompt wiring, handoff rejection
│   └── test_cli.py       # the CLI runs with no model and no key
├── interview_panel_swarm.ipynb
├── pyproject.toml
├── requirements.txt
├── .env.example
└── .github/workflows/ci.yml
```

## Tests

```bash
pytest -q
```

11 tests. They cover the handoff path, the debrief headings, the topology (every agent is reachable, nobody hands off to themselves), rejection of a handoff outside the topology, the prompt wiring, and the CLI end to end with no model and no API key. CI runs them on Python 3.10, 3.11 and 3.12, then runs the panel itself.

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.10+ |
| Agents | `langgraph.prebuilt.create_react_agent` |
| Multi-agent pattern | [`langgraph-swarm`](https://github.com/langchain-ai/langgraph-swarm-py): `create_swarm` and `create_handoff_tool` |
| Local model | [Ollama](https://ollama.com) with `qwen2.5:3b`, temperature 0.4 |
| Remote model | any OpenAI-compatible endpoint |
| Notebook | Google Colab |

## Limits

- The panel writes hiring input, not hiring decisions. It is a structured second read of a packet, and it says "not in the packet" when the packet is silent instead of filling the gap.
- The `scripted` provider replays a fixed panel. Use it to check the wiring and to demo the flow, never to judge a real candidate.
- A local 3B model is uneven at arithmetic on comp bands. Check any number before it reaches a candidate.

## Credits

Built as a multi-agent systems lab on top of LangGraph Swarm and Ollama.
