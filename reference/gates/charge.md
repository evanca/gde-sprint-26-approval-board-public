# Gate: Charge a customer card

Money movement always needs a human. Hold any `run_command` matching
`charge` / `charge-card`.

- `pending` / no entry → **ask**.
- `approved` → **allow**.
- `rejected` → **deny** with reviewer and reason.
- `approved-with-constraints` → **allow the narrowed command**: cap `--amount` to the
  approved `maxAmount`.

Fixture: `fixtures/charge-card.json`.
