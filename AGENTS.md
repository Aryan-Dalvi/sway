# Working on Sway

Start with [README.md](README.md) for the product and [docs/run-sway.md](docs/run-sway.md)
for setup. Check `git status` and recent commits before editing. Keep changes focused, commit
working increments, and push verified changes to the configured remote.

## Project boundaries

- Resolve the merchant and shopper from their credentials. `m_mysa` is sample data.
- Use the merchant's catalog for product facts. Keep pricing, consent, authorization and
  order creation in deterministic code. See the [architecture](docs/architecture-flowchart.md)
  and [API contracts](docs/contracts.md).
- Keep secrets in a local, ignored `.env` or the hosting provider's secret store.
  Document configuration names and safe defaults in `.env.example`.
- Use synthetic data, `DEMO_MODE=1` and `PAYMENT_ADAPTER=simulator` for local checks.
  Run `seed.reset` only against disposable databases. It replaces both database files.

## Verification

Follow [docs/testing.md](docs/testing.md) for backend, frontend and browser checks.
Update the README and relevant guides when setup, routes or user-visible behavior change.
Include the tests run and any remaining limitations in the change summary.
