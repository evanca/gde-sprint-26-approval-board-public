# Gate: Deploy to production

Deploying to prod is irreversible enough to need a human. Hold any `run_command`
whose command contains `deploy` until a decision exists.

- `pending` / no entry → **ask**: held for approval.
- `approved` → **allow**.
- `rejected` → **deny** with the reviewer and reason.
- `approved-with-constraints` → **allow the narrowed command**: rewrite `--env=prod`
  to the approved environment (default `staging`).

Fixture: `fixtures/deploy-prod.json`.
