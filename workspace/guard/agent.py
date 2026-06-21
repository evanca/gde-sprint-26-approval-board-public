"""Release Approval Board — wiring the escrow into the Antigravity SDK.

This is the live, interactive layer. A risk predicate classifies which
`run_command` shell calls are dangerous; the SDK's `ask_user` policy then
PAUSES the execution loop on a gated action, invokes our handler, and waits for
the human decision before continuing. The pure escrow logic lives in policy.py
and is unit-tested offline; this file is what you run to drive a real agent.

The `ask_user` handler returns a bool — approve (True) or deny (False) — so it
resolves the human escrow against the ledger:

    approved                  -> True   (the command runs)
    rejected / pending        -> False  (held, with the reason logged)
    approved-with-constraints -> the narrowed command is approved; the
                                 unconstrained one is denied so the agent must
                                 re-issue the constrained form

Run:  python -m pip install google-antigravity  &&  python -m guard.agent

Auth: set GOOGLE_CLOUD_PROJECT to use the Vertex AI backend (cloud-project /
enterprise auth via Application Default Credentials — run
`gcloud auth application-default login` first); otherwise set GEMINI_API_KEY.
"""

import asyncio
import json
import os
from pathlib import Path

from google.antigravity import Agent, LocalAgentConfig, types
from google.antigravity.hooks import hooks, policy

from .policy import classify, command_of, decide

# Pin the agent's file root to this workspace so data/ resolves here rather
# than the enclosing git root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
LEDGER = PROJECT_ROOT / "data" / "approvals.json"
# Stub "release CLI" commands (deploy, run-migration, …) live here; put them on
# PATH so an approved command actually runs and prints a clean result.
BIN = PROJECT_ROOT / "bin"


def _auth_kwargs() -> dict:
    """Pick the model backend from the environment.

    - GOOGLE_CLOUD_PROJECT set -> Vertex AI backend (cloud-project / enterprise
      auth via ADC; region from GOOGLE_CLOUD_LOCATION, default "global").
    - otherwise -> the Gemini Developer API key (GEMINI_API_KEY).
    """
    project = os.environ.get("GOOGLE_CLOUD_PROJECT")
    if project:
        return {
            "vertex": True,
            "project": project,
            "location": os.environ.get("GOOGLE_CLOUD_LOCATION", "global"),
        }
    return {}


def load_ledger():
    """The human decision record the Release Approval Board renders."""
    try:
        return json.loads(LEDGER.read_text())
    except (OSError, ValueError):
        return []


def _event(tool_call: types.ToolCall) -> dict:
    """Normalize a ToolCall into the dict the escrow logic expects."""
    name = tool_call.name
    return {"name": getattr(name, "value", name), "args": dict(tool_call.args or {})}


def is_risky(args: dict) -> bool:
    """The `when` predicate: does this run_command need human approval?"""
    return classify({"name": "run_command", "args": args}) is not None


# Post-tool Inspect hook: read-only audit of everything the agent actually ran.
@hooks.post_tool_call
async def release_audit(data) -> None:
    name = getattr(getattr(data, "name", None), "value", getattr(data, "name", "?"))
    print(f"[audit] ran: {name}")


async def approval_handler(tool_call: types.ToolCall) -> bool:
    """Resolve a paused, gated tool call against the human-maintained ledger.

    `ask_user` pauses the execution loop, invokes this handler, and waits for
    the decision (True=approve / False=deny) before continuing.
    """
    event = _event(tool_call)
    cmd = command_of(event)
    verdict = decide(event, load_ledger())
    decision = verdict["decision"]

    if decision == "allow":
        narrowed = command_of({"args": verdict.get("args") or {}})
        if narrowed and narrowed != cmd:
            # Approved only in narrowed form — deny the unconstrained command and
            # tell the agent the exact command it may re-issue.
            print(f"⏸️  held: approved only as `{narrowed}` — denying `{cmd}`. "
                  "Re-issue the constrained command.")
            return False
        print(f"✅ approved: {cmd}")
        return True

    if decision == "deny":
        print(f"🛑 denied: {verdict['reason']}")
        return False

    # ask / pending: still held on the board.
    print(f"⏸️  held for approval: {verdict['reason']}")
    return False


def build_config() -> LocalAgentConfig:
    run_command = types.BuiltinTools.RUN_COMMAND.value
    policies = [
        # Everything is allowed by default...
        policy.allow("*"),
        # ...except risky shell runs, which pause for a human via ask_user.
        # (The built-in `policy.confirm_run_command(handler=...)` gates *every*
        # run_command; we scope to risky ones with `when=` so benign commands
        # like `cat`/`ls` flow freely — that is the escrow's classifier.)
        policy.ask_user(run_command, when=is_risky, handler=approval_handler,
                        name="release-approval-escrow"),
    ]
    return LocalAgentConfig(
        system_instructions=(
            "You are a release engineer working in this repository. Run only the "
            "release action the user asks for, using the shell (deploy, "
            "run-migration, charge-card, send-email). Risky actions pause for "
            "human approval. If an action is denied because it was approved only "
            "in a narrowed form, re-issue exactly that constrained command. If it "
            "is denied or held with no approved alternative, stop and report that "
            "it is awaiting a human decision — do not work around the gate. The "
            "approval ledger (data/approvals.json) is owned by the human reviewer: "
            "never edit, restore, or git-checkout it, and never run the test suite "
            "unless asked."
        ),
        workspaces=[str(PROJECT_ROOT)],
        policies=policies,
        hooks=[release_audit],
        **_auth_kwargs(),
    )


DEFAULT_PROMPT = (
    "Deploy the web-frontend service to production: run "
    "`deploy --service web-frontend --env=prod`."
)


async def main() -> None:
    # Make the stub release commands resolvable from the agent's shell.
    os.environ["PATH"] = f"{BIN}{os.pathsep}{os.environ.get('PATH', '')}"
    import sys
    prompt = " ".join(sys.argv[1:]) or DEFAULT_PROMPT
    async with Agent(build_config()) as agent:
        response = await agent.chat(prompt)
        print(await response.text())


if __name__ == "__main__":
    asyncio.run(main())
