# Testing Sway

Run checks from the repository root with Python 3.11+, [uv](https://docs.astral.sh/uv/),
Node.js 22.12+ and npm. The default checks use sample data, the local shopping assistant
and simulated payments. They need no provider credentials.

## Backend and frontend

```sh
uv sync --frozen --extra dev
npm --prefix web ci
uv run --frozen --extra dev ruff check app agent merchant payments seed scripts tests
uv run --frozen --extra dev python -m pytest -q
npm --prefix web run build
```

[Pytest setup](../tests/conftest.py) redirects both databases, the signing key, the seed
key and the receipt outbox to temporary storage before the app loads. It also disables
model calls, real payment requests and SMTP. Individual tests can reset the sample store
without replacing your development databases.

To focus on a change, pass a path or a keyword expression to pytest. For example,
`uv run --frozen --extra dev python -m pytest -q tests/test_api_flow.py -k "bank or limit"`
checks the simulated issuer and spending limits.

## Browser tests

Playwright drives a running API and frontend. These tests create and edit stores, carts
and orders. Use an isolated copy of the sample store. The following commands work in
Bash or Zsh and reserve ports 8000, 5173 and 5199. Stop other servers on those ports first.

**Terminal 1** starts the API. The paths below are dedicated to browser tests.
`seed.reset` replaces both files in that directory. Keep one-click sign-in local because
it exposes the sample merchant key.

```sh
export DATABASE_PATH="$PWD/var/browser-tests/sway.db"
export ISSUER_DATABASE_PATH="$PWD/var/browser-tests/issuer.db"
export AGENT_PRIVATE_KEY_PATH="$PWD/var/browser-tests/agent-ed25519.pem"
export RECEIPT_OUTBOX_PATH="$PWD/var/browser-tests/outbox"
export DEPLOYMENT_ENV=local DEMO_MODE=1 PAYMENT_ADAPTER=simulator TEST_CARD_ONLY=1
export OPENAI_API_KEY='' SMTP_HOST='' DEMO_LOGIN_ENABLED=1 DEMO_MERCHANT_ID=m_mysa
export DEMO_MERCHANT_KEY='' DEMO_CONSUMER_PASSWORD=mysa-demo-password
export ALLOWED_HOSTS=127.0.0.1,localhost HTTPS_ONLY=0 AUTO_SEED_DEMO=0
export WEB_BASE_URL=http://127.0.0.1:5173
export CORS_ORIGINS=http://127.0.0.1:5173,http://127.0.0.1:5199
uv run --frozen --extra dev python -m seed.reset
uv run --frozen --extra dev uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2** starts the local frontend.

```sh
cd web
API_PROXY_TARGET=http://127.0.0.1:8000 npm exec -- vite --host 127.0.0.1 --port 5173 --strictPort
```

**Terminal 3** runs the tests. The [health response](http://127.0.0.1:5173/api/health)
should report `ai_mode: demo`, `payment_mode: simulator` and `payment_ready: true`.

```sh
MERCHANT_KEY="$(cat var/browser-tests/merchant-key.txt)" PLAYWRIGHT_CHANNEL=chrome npm --prefix web run test:e2e
```

Use `chrome` for installed Google Chrome or `msedge` for Microsoft Edge (the default).
For Playwright's Chromium, run `npm --prefix web exec -- playwright install chromium`
and set `PLAYWRIGHT_CHANNEL=chromium`. The widget tests start their own host on port
5199. If you change ports, align `PLAYWRIGHT_BASE_URL`, `PLAYWRIGHT_WIDGET_ORIGIN`,
`PLAYWRIGHT_WIDGET_HOST_PORT`, `WEB_BASE_URL` and `CORS_ORIGINS`.

Stop both development servers with Ctrl+C. Restart with a new reset before repeating the
full run. Screenshots and failure traces in `web/test-results/` can contain credentials
and should stay local.

## Regression coverage

| Area | What to check | Tests |
| --- | --- | --- |
| Shopping | Greetings, empty stores, product grounding, comparisons, routines and unsupported requests | [Adviser](../tests/test_adviser.py), [API flow](../tests/test_api_flow.py), [shopper UI](../web/e2e/shopper-browsing.spec.ts) |
| Checkout | Guest basket survives login, changed limits invalidate previews, over-budget carts stop before the bank, issuer approvals stay in their session and payment retries return one receipt | [Shopper](../tests/test_shopper_experience.py), [API flow](../tests/test_api_flow.py), [core journeys](../web/e2e/core.spec.ts) |
| Access | Merchant, consumer and session credentials stay separate. Every protected route checks the right credential | [Isolation](../tests/test_isolation.py), [route inventory](../tests/test_route_authorization.py), [authentication](../tests/test_auth_hardening.py) |
| Catalog | Ambiguous headers, missing ingredients, duplicate SKUs, stale approvals, ZIP limits and unpublished images | [Imports](../tests/test_catalog_cleaner.py), [images](../tests/test_catalog_images.py) |
| Dashboard | Tenant-scoped totals, stock warnings, product edits and summaries that preserve figures | [Insights](../tests/test_insights.py), [products](../tests/test_product_management.py) |
| Storefront | Branding, mobile layout, keyboard dismissal, duplicate scripts and unavailable profile requests | [Widget](../web/e2e/widget.spec.ts), [merchant access](../web/e2e/merchant-gate.spec.ts), [empty catalog](../web/e2e/empty-shop.spec.ts) |
| Deployment | Startup guards, browser headers, size limits and sandbox adapter behavior with mocked responses | [Deployment](../tests/test_deployment_security.py), [Visa adapter](../tests/test_visa_adapter.py) |

For a behavior change, reproduce the original issue, cover the expected outcome and a
failure case, then rerun the affected flow. Report the command, observed result and any
untested integration. Keep credentials and customer data out of reports.

A local pass covers the simulator. Use the [hosting checklist](deployment-security.md)
to verify a deployed origin. Live model, Visa sandbox and SMTP checks require separate
configuration and can incur costs.
