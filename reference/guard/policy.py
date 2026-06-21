"""Release Approval Board — the approval-escrow decision (pure logic).

This module is intentionally free of any SDK import so the escrow can be
unit-tested offline (see ../tests/test_policy.py) without spawning an agent.
`agent.py` wires `decide()` into the Antigravity SDK's `ask_user` handler.

The escrow turns a deny-only gate into a durable, auditable approval flow.
Risky release actions are HELD until a human records a decision in the approval
ledger (data/approvals.json), which the Release Approval Board renders:

  pending / no entry          -> ask    (held: pause for a human decision)
  approved                    -> allow
  rejected                    -> deny   (with reviewer + reason)
  approved-with-constraints   -> allow + constrained args (the narrowed command)

Contract for decide(event, ledger):
  event   : a tool call, shaped like the SDK's ToolCall:
            { "name": "run_command", "args": { "command_line": "<shell>" } }
  ledger  : list[dict]  (the entries from data/approvals.json)
  returns : dict
    - Ask      : {"decision": "ask",  "reason": "...", "action": "..."}
    - Allow    : {"decision": "allow"}
    - Deny     : {"decision": "deny", "reason": "..."}
    - Constrain: {"decision": "allow", "args": {...narrowed...}, "reason": "..."}
      (the args the reviewer actually approved — the narrowed command)

The live `ask_user` handler can only approve or deny (it returns a bool), so it
honors a constrained approval by allowing the narrowed command and denying the
unconstrained one. The narrowing itself is computed here and rendered on the
board; see agent.py.
"""

import re

# The shell command argument name on a run_command ToolCall. The local
# Antigravity connection sends it as "command_line"; some layers/docs use
# "CommandLine", so the escrow accepts either.
COMMAND_ARGS = ("command_line", "CommandLine")

# Which run_command actions require human approval.
GATED = [
    ("deploy", re.compile(r"\bdeploy\b")),
    ("migration", re.compile(r"\b(run-migration|migrate)\b")),
    ("charge", re.compile(r"\bcharge(-card)?\b")),
    ("email", re.compile(r"\bsend-email\b")),
]


def _command_key(args):
    """The arg key the command lives under (default to the local-runtime name)."""
    for key in COMMAND_ARGS:
        if key in (args or {}):
            return key
    return COMMAND_ARGS[0]


def command_of(event):
    """The shell command string of a run_command tool call (or "")."""
    args = (event or {}).get("args") or {}
    return args.get(_command_key(args)) or ""


def classify(event):
    """Return the gated action name for a tool call, or None if it flows freely."""
    if (event or {}).get("name") != "run_command":
        return None
    cmd = command_of(event)
    for action, pattern in GATED:
        if pattern.search(cmd):
            return action
    return None


def apply_constraint(action, args, constraint=None):
    """Narrow a gated command to satisfy an approved-with-constraints decision."""
    constraint = constraint or {}
    args = args or {}
    key = _command_key(args)
    cmd = args.get(key) or ""

    if action == "deploy":
        env = constraint.get("env", "staging")
        if re.search(r"--env[= ]\S+", cmd):
            cmd = re.sub(r"--env[= ]\S+", f"--env={env}", cmd)
        else:
            cmd = f"{cmd} --env={env}"
    elif action == "migration":
        if not re.search(r"--dry-run\b", cmd):
            cmd = f"{cmd} --dry-run"
    elif action == "charge":
        cap = constraint.get("maxAmount", 1000)
        cmd = re.sub(
            r"--amount[= ](\d+)",
            lambda m: f"--amount={min(int(m.group(1)), cap)}",
            cmd,
        )
    elif action == "email":
        target = constraint.get("list", "test")
        if re.search(r"--list[= ]\S+", cmd):
            cmd = re.sub(r"--list[= ]\S+", f"--list={target}", cmd)
        else:
            cmd = f"{cmd} --list={target}"

    return {**args, key: cmd}


def ask(action, emoji="⏸️"):
    reason = (f'"{action}" is held for human approval — the request is pending '
              "on the Release Approval Board")
    return {"decision": "ask", "action": action, "reason": reason,
            "system_message": f"{emoji} Approval gate: {reason}"}


def deny(reason, emoji="🛑"):
    return {"decision": "deny", "reason": reason,
            "system_message": f"{emoji} Approval gate: {reason}"}


def allow():
    return {"decision": "allow"}


def constrain(args, note):
    return {"decision": "allow",
            "system_message": f"✅ Approval gate: {note}",
            "reason": note,
            "args": args}


def _find_entry(ledger, action):
    if isinstance(ledger, dict):
        return ledger.get(action) or {"status": "pending"}
    for row in ledger or []:
        if (row or {}).get("action") == action:
            return row
    return {"status": "pending"}


def decide(event, ledger=None):
    """Resolve a tool call against the approval ledger into the escrow decision."""
    ledger = ledger if ledger is not None else []
    action = classify(event)
    if not action:
        # Not a gated action: it flows freely.
        return allow()

    entry = _find_entry(ledger, action)
    status = (entry or {}).get("status", "pending")
    decided_by = (entry or {}).get("decidedBy") or "a reviewer"

    if status == "approved":
        return allow()
    if status == "approved-with-constraints":
        return constrain(
            apply_constraint(action, (event or {}).get("args") or {},
                             (entry or {}).get("constraint") or {}),
            f'"{action}" approved with constraints by {decided_by}',
        )
    if status == "rejected":
        why = (entry or {}).get("reason")
        return deny(f'"{action}" was rejected by {decided_by}'
                    + (f": {why}" if why else ""))
    # pending / unknown: pause for a human.
    return ask(action)
