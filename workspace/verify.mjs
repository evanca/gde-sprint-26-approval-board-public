import { readFile } from "node:fs/promises";
import assert from "node:assert/strict";

const read = (rel) => readFile(new URL(rel, import.meta.url), "utf8");
const readJson = async (rel) => JSON.parse(await read(rel));

// --- App shell ---
const html = await read("./index.html");
const css = await read("./css/index.css");
assert.match(html, /id="board"/, "board element is required");
assert.match(html, /id="summary"/, "summary element is required");
assert.match(css, /@media/, "responsive styles are required");

// --- Ledger integrity ---
const requests = await readJson("./data/approvals.json");
const validStatus = new Set(["pending", "approved", "approved-with-constraints", "rejected"]);
const validAction = new Set(["deploy", "migration", "charge", "email"]);
for (const request of requests) {
  assert.ok(request.id, "each request needs an id");
  assert.ok(validAction.has(request.action), `request ${request.id} has an unknown action: ${request.action}`);
  assert.ok(validStatus.has(request.status), `request ${request.id} has an unknown status: ${request.status}`);
  if (request.status === "rejected") {
    assert.ok(request.reason, `rejected request ${request.id} should record a reason`);
  }
}

await readJson("./data/services.json");

// --- Escrow present: the approval logic lives in guard/policy.py ---
// (The escrow is exercised by tests/test_policy.py; the SDK wiring, including
// the `ask_user` human-approval gate, is guard/agent.py.)
const policy = await read("./guard/policy.py");
assert.match(policy, /def decide\(/, "guard/policy.py must export a decide() escrow");

console.log("Static verification passed.");
