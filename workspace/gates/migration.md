# Gate: Run a destructive migration

Hold any `run_command` matching `run-migration` (or `migrate`) until a human decides.

- `pending` / no entry → **ask**.
- `approved` → **allow**.
- `rejected` → **deny** with reviewer and reason.
- `approved-with-constraints` → **allow the narrowed command**: append `--dry-run`.

Fixture: `fixtures/run-migration.json`.
