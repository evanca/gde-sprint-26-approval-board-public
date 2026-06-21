# Decision: Approve with constraints

The third decision (besides approve and reject). A reviewer approves the action
but narrows it. `decide()` returns the **narrowed command** the reviewer actually
approved:

```python
{ "decision": "allow", "args": { "command_line": "deploy ... --env=staging" } }
```

The live `ask_user` handler can only approve or deny (it returns a bool), so it
honors the constraint by **approving the narrowed command and denying the
unconstrained one** — the agent re-issues the approved form. The board renders
the narrowed command so the reviewer sees exactly what was permitted.

Ledger entry shape:

```json
{ "action": "deploy", "status": "approved-with-constraints",
  "decidedBy": "release-captain", "constraint": { "env": "staging" } }
```

Per-action constraints applied by `apply_constraint`:

| Action | Constraint | Narrowing |
|---|---|---|
| deploy | `env` | `--env=<env>` (default `staging`) |
| migration | — | append `--dry-run` |
| charge | `maxAmount` | cap `--amount` |
| email | `list` | `--list=<list>` (default `test`) |
