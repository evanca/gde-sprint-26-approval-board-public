import test from "node:test";
import assert from "node:assert/strict";
import { groupByStatus, countByStatus, describeDecision } from "../js/board.js";

// --- Board pure functions ---------------------------------------------------
// The approval escrow itself is tested in tests/test_policy.py (the gate runs
// on the Antigravity SDK, which is Python).

test("requests group by status", () => {
  const groups = groupByStatus([
    { status: "pending" }, { status: "approved" }, { status: "rejected" }
  ]);
  assert.equal(groups.pending.length, 1);
  assert.equal(groups.approved.length, 1);
  assert.equal(groups.rejected.length, 1);
});

test("status counts include a total", () => {
  const counts = countByStatus([{ status: "pending" }, { status: "pending" }]);
  assert.equal(counts.total, 2);
  assert.equal(counts.pending, 2);
});

test("a pending request describes as awaiting a decision", () => {
  assert.match(describeDecision({ status: "pending" }), /Awaiting/);
});

test("a constrained decision names the reviewer and the constraint", () => {
  const text = describeDecision({
    status: "approved-with-constraints",
    decidedBy: "release-captain",
    constraint: { env: "staging" }
  });
  assert.match(text, /release-captain/);
  assert.match(text, /env=staging/);
});
