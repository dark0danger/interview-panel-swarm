# Interview Panel

A swarm of five agents that go over a CV and a job description the way a hiring panel would. Each agent hands the interview to the next one directly, and the Panel Lead writes the debrief at the end. It uses LangGraph Swarm and runs on a local Ollama model (`qwen2.5:3b`) by default.

Python 3.10+. No API key is needed unless you pick a hosted model.

There is no supervisor in this project. Every agent has handoff tools for the colleagues it is allowed to pass the interview to, and the path through the panel is decided while it runs.

## How a panel runs

```mermaid
flowchart LR
    P["Panel Lead<br/>frames the panel,<br/>writes the debrief"]
    S["Screener<br/>fit, seniority, gaps"]
    T["Technical Interviewer<br/>depth behind the claims"]
    R["Pressure Tester<br/>thin claims, contradictions"]
    C["Comp and Offer<br/>level, band, negotiation"]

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

Solid lines are the path taken in the sample run below. Dotted lines are the other handoffs an agent is allowed to make.

## The agents

| Agent | Role | Can hand off to |
|---|---|---|
| Panel Lead (entry) | Frames what the packet has to prove, routes to the others, writes the final debrief | Screener, Technical, Pressure, Comp |
| Screener | Recruiter read: years against the must-haves, seniority against the level, gaps | Technical, Pressure, Panel Lead |
| Technical Interviewer | Turns each CV claim into questions that show whether the depth is real | Pressure, Comp, Panel Lead |
| Pressure Tester | Finds claims that look strong but are thin, and writes follow-ups for them | Technical, Comp, Panel Lead |
| Comp and Offer | Level the packet supports, opening range, walk-away, competing offers | Panel Lead, Screener |

Two rules apply:

- A handoff carries the report the agent just wrote, and control moves right away. Agents do not talk to each other any other way.
- Only the Panel Lead writes the debrief. When a specialist hands the panel back, the Lead either routes it on or closes.

## What the debrief contains

| Section | Content |
|---|---|
| Hire signal | Strong hire, Hire, Lean hire or No hire, with one sentence of reasoning |
| Strengths | Three claims the panel found in the packet |
| Risks | What is unproven, what the packet contradicts, what could fail in the first six months |
| Questions to ask | Follow-ups for the next round |
| Offer and level | Level, opening range, walk-away, and how to handle the number conversation |
| Next step | One action for the hiring manager |

## Quick start

### 1. Bundled demo, no model and no key

```bash
git clone https://github.com/dark0danger/interview-panel-swarm
cd interview-panel-swarm
pip install -r requirements.txt

python -m interview_panel --demo            # the debrief
python -m interview_panel --demo --trace    # every agent's report
```

`--demo` uses the `scripted` provider. It is not a language model. It replays a fixed panel for the bundled CV and job description, so the swarm wiring can be run and tested on any machine in a few seconds. No real model was run to produce the sample output below. To review a real packet, use one of the options that follow.

### 2. A local model with Ollama

```bash
# terminal 1
ollama serve
ollama pull qwen2.5:3b

# terminal 2
python -m interview_panel --cv examples/cv_amira.txt --jd examples/jd_senior_backend.txt --trace
```

Ollama is the default provider. Set `OLLAMA_MODEL` and `OLLAMA_BASE_URL` to change the model or the endpoint.

### 3. Any OpenAI-compatible endpoint

```bash
pip install langchain-openai
export OPENAI_API_KEY=...
export OPENAI_BASE_URL=...          # optional, for Groq, Together, vLLM, ...
python -m interview_panel --provider openai --cv my_cv.txt --jd my_jd.txt
```

For Groq you can use `--provider groq` with `OPENAI_API_KEY` set.

### Colab

Open `interview_panel_swarm.ipynb` in Colab and run the cells. The notebook clones this repo, installs the requirements, pulls `qwen2.5:3b` through Ollama and runs the panel.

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

`run_panel` returns the message list, the handoff path, each agent's report, and the debrief with its author.

## Sample run

This is the output of the scripted demo, so the handoff path and the text are fixed.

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

`--trace` prints all six reports in order, so you can follow the handoffs.

## Swarm instead of supervisor

A supervisor pipeline runs the same agents in the same order each time. Here the route depends on the packet:

- The Screener can skip the technical round and hand a thin packet back to the Lead.
- The Technical Interviewer can go straight to Comp when the CV clears the bar.
- The Pressure Tester can send the panel back to Technical for a second set of questions.
- After every report, the Panel Lead decides whether the panel is finished.

The handoff graph is plain data (`hands_off_to` in `interview_panel/prompts.py`), so you can change the topology without touching the graph code.

## Project structure

```
.
├── interview_panel/
│   ├── prompts.py        # the five roles, the packet format and the system prompts
│   ├── agents.py         # one ReAct agent per role, with its handoff tools
│   ├── graph.py          # create_swarm(...).compile() and the run trace
│   ├── models.py         # providers: ollama, openai-compatible, scripted
│   ├── scripted.py       # the fixed panel the scripted provider replays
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

There are 11 tests. They check the handoff path, the debrief headings, the topology (every agent is reachable and none hands off to itself), that a handoff outside the topology is rejected, the prompt wiring, and the CLI end to end with no model and no API key. CI runs them on Python 3.10, 3.11 and 3.12, then runs the demo panel.

## Stack

| Layer | Tool |
|---|---|
| Language | Python 3.10+ |
| Agents | `langgraph.prebuilt.create_react_agent` |
| Multi-agent pattern | [`langgraph-swarm`](https://github.com/langchain-ai/langgraph-swarm-py): `create_swarm` and `create_handoff_tool` |
| Local model | [Ollama](https://ollama.com) with `qwen2.5:3b`, temperature 0.4 |
| Remote model | any OpenAI-compatible endpoint |
| Notebook | Google Colab |

## Limits

- The output is input for a hiring decision, not the decision. The agents are told to write "not in the packet" when the packet is silent instead of guessing.
- The `scripted` provider replays a fixed panel. Use it to check the wiring or show the flow, not to judge a real candidate.
- A local 3B model is unreliable at arithmetic on comp bands. Check any number before it goes to a candidate.
- The real-model path (Ollama) has not been run end to end yet. Only the swarm wiring was tested, with the scripted provider.

## Credits

Written as a multi-agent systems lab on top of LangGraph Swarm and Ollama.
