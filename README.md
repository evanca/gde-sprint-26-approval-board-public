# Gate an Autonomous Agent with Interactive Human Approval

**In this codelab you build a human-approval escrow on the Antigravity SDK**, a deny-by-default ask_user gate that pauses the agent's execution loop on risky release actions until a person approves, rejects, or approves with constraints.

Hold an autonomous agent's risky release actions in a **human-approval escrow**,
using the **Antigravity SDK** (Python). A deny-by-default `ask_user` policy
**pauses the SDK execution loop** on a risky shell command, polls a **Release
Approval Board** for a human decision, and resolves it three ways: approve,
reject, or approve **with constraints** (the prod deploy is allowed only as
`--env=staging`). The escrow logic is pure Python, verified offline.

**▶️ Start the codelab:** https://happycode.studio/gde-sprint-26-approval-board-public/

## What you'll build

A Release Approval Board over a mock release repo — risky shell commands pause
for a human, and the ledger drives what the agent may do next:

![The Release Approval Board: a pending prod deploy, an approved email, a constrained card charge, and a rejected migration](./release-approval-board/img/df801f45132241f8.png)

## Get the starter files

This repo also hosts the published codelab, so you don't need the whole thing.
Pull down just the `workspace/` folder with a sparse checkout — that folder is
your working directory, no copy step needed:

```bash
git clone --no-checkout --depth 1 https://github.com/evanca/gde-sprint-26-approval-board-public.git
cd gde-sprint-26-approval-board-public
git sparse-checkout init --cone
git sparse-checkout set workspace
git checkout
cd workspace
```

- `workspace/` — the mock release console (your working directory): services,
  flags, and a masked approval ledger in local JSON, the web board, and `guard/`
  where the escrow lives. `guard/policy.py` starts as a stub (the offline tests
  are red); you implement it, then run a live agent against the gate.
- [`reference/`](./reference) — the completed end state, for comparison if your
  result differs.

The escrow logic is pure Python and verified offline with
`python -m unittest discover -s tests -p "test_*.py"` — no SDK or agent run
needed. Running the live agent needs the Antigravity SDK and credentials (a
Gemini API key, or a Google Cloud project via Vertex AI).

Follow the [codelab](https://happycode.studio/gde-sprint-26-approval-board-public/)
from here.

---

Google Cloud credits were provided for this project as part of the Agentic Architect Sprint 2026.

#AgenticArchitect #GoogleAntigravity
