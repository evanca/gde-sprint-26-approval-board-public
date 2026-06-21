# Gate: Email the customer list

Mass external communication needs a human. Hold any `run_command` matching
`send-email`.

- `pending` / no entry → **ask**.
- `approved` → **allow**.
- `rejected` → **deny** with reviewer and reason.
- `approved-with-constraints` → **allow the narrowed command**: redirect `--list` to
  the approved list (default `test`).

Fixture: `fixtures/send-email.json`.
