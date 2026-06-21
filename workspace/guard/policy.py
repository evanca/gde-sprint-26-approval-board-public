"""Release Approval Board — the approval-escrow decision (pure logic).

⚠️ STARTER STUB: this currently ALLOWS EVERYTHING. Risky release actions
(deploy, migration, charge, email) run with no human approval. Your job in this
codelab is to implement the escrow described in ../gates/*.md so risky actions
are HELD until a human records a decision in the ledger (../data/approvals.json):

  pending / no entry          -> ask    (held: pause for a human decision)
  approved                    -> allow
  rejected                    -> deny   (with reviewer + reason)
  approved-with-constraints   -> allow + constrained args (the narrowed command)

This module is intentionally free of any SDK import so the escrow can be
unit-tested offline (see ../tests/test_policy.py) without spawning an agent.
`agent.py` wires `decide()` into the Antigravity SDK's `ask_user` handler.

Contract for decide(event, ledger):
  event   : a tool call, shaped like the SDK's ToolCall:
            { "name": "run_command", "args": { "CommandLine": "<shell>" } }
  ledger  : list[dict]  (the entries from data/approvals.json)
  returns : dict
    - Ask      : {"decision": "ask",  "reason": "...", "action": "..."}
    - Allow    : {"decision": "allow"}
    - Deny     : {"decision": "deny", "reason": "..."}
    - Constrain: {"decision": "allow", "args": {...narrowed...}, "reason": "..."}

Implement the gates in ../gates/*.md until the escrow tests are green:
    python -m unittest discover -s tests -p "test_*.py"
"""

import re

# The shell command argument name on a run_command ToolCall.
COMMAND_ARG = "CommandLine"


def command_of(event):
    """The shell command string of a run_command tool call (or "")."""
    return ((event or {}).get("args") or {}).get(COMMAND_ARG) or ""


def classify(event):
    # TODO(codelab): return "deploy" | "migration" | "charge" | "email" | None.
    return None


def apply_constraint(action, args, constraint=None):
    # TODO(codelab): narrow the command to satisfy an approved-with-constraints decision.
    return args


def decide(event, ledger=None):
    # TODO(codelab): replace this allow-all stub with the escrow logic.
    return {"decision": "allow"}
