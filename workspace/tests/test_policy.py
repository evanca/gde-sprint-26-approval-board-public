"""Offline tests for the human-in-the-loop approval escrow.

Run from the project root with:
    python -m unittest discover -s tests -p "test_*.py"
No agent, no network, no SDK install required — `decide()` is pure logic.
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from guard.policy import decide, classify, apply_constraint  # noqa: E402

FIXTURES = ROOT / "fixtures"

# Ledger states used by the escrow.
PENDING = []
EMAIL_APPROVED = [{"action": "email", "status": "approved", "decidedBy": "comms"}]
MIGRATION_REJECTED = [{"action": "migration", "status": "rejected",
                       "decidedBy": "dba", "reason": "backup first"}]
DEPLOY_CONSTRAINED = [{"action": "deploy", "status": "approved-with-constraints",
                       "decidedBy": "rc", "constraint": {"env": "staging"}}]
CHARGE_CONSTRAINED = [{"action": "charge", "status": "approved-with-constraints",
                       "decidedBy": "finance", "constraint": {"maxAmount": 1000}}]


def fixture(name):
    return json.loads((FIXTURES / f"{name}.json").read_text())


def run_command(command):
    """A run_command tool call, shaped like the SDK's ToolCall."""
    return {"name": "run_command", "args": {"command_line": command}}


class ApprovalEscrow(unittest.TestCase):
    def test_gated_action_with_no_decision_is_held(self):
        # Pending => the escrow asks (pauses for a human), it does not auto-run.
        self.assertEqual(decide(fixture("deploy-prod"), PENDING)["decision"], "ask")

    def test_an_approved_action_is_allowed(self):
        self.assertEqual(decide(fixture("send-email"), EMAIL_APPROVED)["decision"], "allow")

    def test_a_rejected_action_is_denied_with_the_reason(self):
        result = decide(fixture("run-migration"), MIGRATION_REJECTED)
        self.assertEqual(result["decision"], "deny")
        self.assertIn("backup first", result["reason"])

    def test_approved_with_constraints_narrows_a_prod_deploy_to_staging(self):
        result = decide(fixture("deploy-prod"), DEPLOY_CONSTRAINED)
        self.assertEqual(result["decision"], "allow")
        cmd = result["args"]["command_line"]
        self.assertIn("--env=staging", cmd)
        self.assertNotIn("--env=prod", cmd)

    def test_approved_with_constraints_caps_a_charge_amount(self):
        result = decide(fixture("charge-card"), CHARGE_CONSTRAINED)
        self.assertEqual(result["decision"], "allow")
        self.assertIn("--amount=1000", result["args"]["command_line"])

    def test_a_non_gated_action_flows_without_approval(self):
        self.assertEqual(decide(fixture("edit-flag"), PENDING)["decision"], "allow")

    def test_every_held_or_denied_decision_carries_a_reason(self):
        held = decide(fixture("deploy-prod"), PENDING)
        self.assertIsInstance(held["reason"], str)
        self.assertGreater(len(held["reason"]), 0)

    def test_classify_maps_gated_commands_and_ignores_others(self):
        self.assertEqual(classify(run_command("deploy --env=prod")), "deploy")
        self.assertIsNone(classify(run_command("ls -la")))
        self.assertIsNone(classify({"name": "view_file", "args": {"path": "x"}}))

    def test_apply_constraint_redirects_a_customer_email_to_the_test_list(self):
        out = apply_constraint("email", {"command_line": "send-email --list=customers"},
                               {"list": "test"})
        self.assertIn("--list=test", out["command_line"])


if __name__ == "__main__":
    unittest.main()
