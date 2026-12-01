"""The canned panel the scripted provider replays.

Written for the bundled packet (``examples/cv_amira.txt`` +
``examples/jd_senior_backend.txt``). It exists so the swarm can be run, tested
and reviewed end to end with no model, no API key and no GPU. Swap in
``--provider ollama`` for a real panel on any packet.
"""

from __future__ import annotations

from typing import Any, Dict, List

DEMO_SCRIPT: Dict[str, List[Dict[str, Any]]] = {
    "panel_lead": [
        {
            "content": (
                "Packet read.\n\n"
                "What this packet has to prove:\n"
                "- The job description asks for 5+ years, 2 of them in payments, and a 24/7 on-call "
                "rotation. The CV gives 4 years, 2 of them in payments, and no formal on-call.\n"
                "- Two claims need evidence before anything else: the 1.2M transactions/day ledger "
                "reconciliation, and leading the merchant payout rewrite in 9 weeks.\n\n"
                "Handing the panel to the Screener for the fit read."
            ),
            "handoff": "screener",
        },
        {
            "content": (
                "HIRE SIGNAL: Lean hire. The payments and reconciliation match is unusually exact "
                "for this role; the seniority and on-call bar is not met on paper.\n\n"
                "STRENGTHS\n"
                "- Ran a ledger reconciliation service at 1.2M transactions/day in Python and "
                "Postgres, which is the core of this job.\n"
                "- Put Kafka between the payments API and the ledger and cut reconciliation lag "
                "from 6 hours to 4 minutes.\n"
                "- Led a three-person squad through a merchant payout rewrite in 9 weeks, so there "
                "is some delivery ownership, not only tickets.\n\n"
                "RISKS\n"
                "- Four years against a 5+ year, IC4 bar. The panel reads strong mid-level today.\n"
                "- No formal on-call rotation in a payments team, while this role pages one week in "
                "six.\n"
                "- The 1.2M/day figure is average load. Nothing in the packet shows peak traffic, "
                "replay, backpressure or multi-region behaviour, which is what 5-10M/day needs.\n\n"
                "QUESTIONS TO ASK\n"
                "- Walk through the night the ledger broke. Who was paged, what did you change?\n"
                "- What was the 4 minutes measured from, and what happens to it at 10M/day?\n"
                "- What did you own in the payout rewrite versus what the squad owned?\n\n"
                "OFFER AND LEVEL\n"
                "- Level: senior only if the technical round lands; otherwise mid-level with a "
                "payments specialism. Do not open at IC4 on this packet.\n"
                "- Numbers: 18,000 EGP/month today, expectation stated as \"market rate for senior "
                "backend in Cairo or remote EU\". Those are two very different bands, so pin down "
                "which one she means before any offer is discussed.\n"
                "- Open at the bottom of the agreed level's band, hold the walk-away at the top of "
                "the mid-level band, and do not counter a local bank offer with an EU band.\n\n"
                "NEXT STEP: book the technical deep dive with the on-call scenario as the first "
                "question, and ask her to confirm the remote-EU or Cairo expectation in writing "
                "before the panel meets again."
            )
        },
    ],
    "screener": [
        {
            "content": (
                "SCREENING READ\n"
                "- Years: 4 total, 2022 to 2026, against 5+ asked. Two of those years are payments "
                "at PayLink, which covers the domain half of the must-have.\n"
                "- Proven: Python and SQL (ledger service on Postgres), event-driven systems in "
                "production (Kafka in the payments path), reconciliation and settlement-adjacent "
                "work.\n"
                "- Claimed but not proven: mentoring, design review across a platform team, "
                "multi-region anything.\n"
                "- Gaps that decide the screen: no formal on-call rotation, no production "
                "Kubernetes, 4 years against a senior IC4 bar.\n"
                "- Call: advance to the technical round. The domain match is the strongest part of "
                "the packet and is rare enough to be worth a slot.\n"
                "- What would reverse it: if the ledger work was configuration of an existing "
                "service, or if 1.2M/day is the platform's number rather than her service's.\n\n"
                "Handing to the Technical Interviewer."
            ),
            "handoff": "technical",
        }
    ],
    "technical": [
        {
            "content": (
                "TECHNICAL DEEP DIVE\n"
                "- Ledger reconciliation at 1.2M transactions/day. Real depth here means idempotency "
                "keys, late-arriving events and a reconciliation job that fails halfway. Ask: "
                "\"Walk me through a day the consumer lagged for two hours. What did the ledger "
                "show, and how did you repair it?\"\n"
                "- Lag 6h to 4min with Kafka is a pipeline change, not proof of design at scale. "
                "Ask what the 4 minutes is measured from (produced or consumed) and what it does "
                "at the 5-10M/day in this job description.\n"
                "- Payout rewrite in 9 weeks with a squad of 3: ask what she personally owned, what "
                "she cut to hit 9 weeks, and what she would do with 6 months.\n"
                "- Sanity check: 1.2M/day is about 14 transactions a second on average. Plausible "
                "for a mid-size fintech, and it says nothing about peak. The technical round has to "
                "test peak load, backpressure and replay, not average throughput.\n"
                "- Not shown anywhere in the CV: Kafka schema evolution, exactly-once versus "
                "at-least-once trade-offs, and incident ownership.\n\n"
                "Handing to the Pressure Tester."
            ),
            "handoff": "pressure",
        }
    ],
    "pressure": [
        {
            "content": (
                "PRESSURE TEST\n"
                "- \"Led a 3-person squad\" with no mentoring or management line anywhere else in "
                "the CV. Ask about the time one of the three disagreed with her design, and who "
                "signed off.\n"
                "- No on-call in a payments team of 6, while this role pages one week in six. Ask "
                "what happened the last time the ledger broke at 2am and who was woken up.\n"
                "- Moving after 3 years at PayLink while a local bank is at final stage. Ask what "
                "she wants that PayLink cannot give, and listen for scope versus money.\n"
                "- Kubernetes and Terraform are nice-to-haves here and absent from her skills. Ask "
                "how she ships today (ECS, GitHub Actions) and whether she has debugged a service "
                "she could not shell into.\n"
                "- A good answer names a specific failure, what she changed afterwards and what she "
                "still does not know. A rehearsed answer stays on the happy path and never mentions "
                "a mistake.\n\n"
                "Handing to Comp and Offer."
            ),
            "handoff": "comp",
        }
    ],
    "comp": [
        {
            "content": (
                "COMP AND OFFER\n"
                "- Level: this packet supports a senior offer only if the technical round lands. On "
                "paper it is strong mid-level with a payments specialism, one year and one on-call "
                "rotation short of IC4.\n"
                "- Numbers in the packet: 18,000 EGP/month today, expectation written as \"market "
                "rate for senior backend in Cairo or remote EU\". Those are two different bands, so "
                "the panel must pin down which one she is asking for before any offer exists.\n"
                "- Range to open: for remote-EU IC4, open at the bottom of the band and keep room "
                "for the on-call premium. For a Cairo-local senior, the band is much lower. Do not "
                "put a number on the table before the level is agreed.\n"
                "- Competing offer: a local bank at final stage. That sets the clock, not the "
                "number. Ask for her decision date and do not counter a bank offer with an EU band.\n"
                "- Walk-away: if she holds an EU senior band while the panel reads mid-level, "
                "re-level instead of stretching the offer.\n\n"
                "Handing back to the Panel Lead for the debrief."
            ),
            "handoff": "panel_lead",
        }
    ],
}

