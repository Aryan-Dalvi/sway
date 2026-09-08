# Hosting Sway safely

Last reviewed: **2026-09-08 14:45 SGT (T+243:45)**. The event timeline is over; this is a
post-event release-hardening recommendation for the team and Y4 to approve.

## Decision

The current application can be placed on the public internet as a **demonstration with synthetic
data and simulated payments** after the checklist below is satisfied. It is **not** a production
commerce or PCI card-entry system. Do not use it for real cardholder data, real merchant secrets,
or customer records until the prototype boundaries at the end of this document are replaced.

Production-mode startup now fails closed when the most dangerous demo settings are present. That
guard is necessary, but it does not configure the hosting provider, DNS, TLS, backups, or an edge
rate limiter for you.

## Required environment

Keep values in the hosting provider's secret/configuration store, never in the repository. A public
demo should start from this shape:

```dotenv
DEPLOYMENT_ENV=production
DEMO_MODE=1
PAYMENT_ADAPTER=simulator
TEST_CARD_ONLY=1

DEMO_LOGIN_ENABLED=0
AUTO_SEED_DEMO=0
API_DOCS_ENABLED=0

HTTPS_ONLY=1
API_BASE_URL=https://sway.example.com/api
WEB_BASE_URL=https://sway.example.com
ALLOWED_HOSTS=sway.example.com
CORS_ORIGINS=https://sway.example.com,https://merchant.example.com
MAX_REQUEST_BODY_BYTES=31457280
```

- Prefer one origin, proxying `/api` to FastAPI and serving only `web/dist` as static content.
- Add an explicit HTTPS CORS origin for each external merchant site that embeds `widget.js`. Never
  use `*`, a regular expression matching every site, or an HTTP origin in production.
- If TLS terminates at a reverse proxy, forward the original scheme and configure Uvicorn to trust
  proxy headers **only from that proxy**. Verify `HTTPS_ONLY=1` does not create a redirect loop.
- Keep `DEMO_MODE=1` unless live-model quality is required. If live AI is enabled, set a provider
  spend cap and enforce distributed per-IP and per-merchant quotas at the edge.
- Keep the signing key, SQLite files, Visa certificates, and receipt outbox on private persistent
  storage. Never serve the repository root, `.env`, `var/`, or `visa/` as static files.

The API adds trusted-host checks, an application-level 30 MiB request cap, explicit CORS methods and
headers, no-store/nosniff/referrer/permissions headers, and HSTS when HTTPS-only mode is active.
Authenticated abuse limits also exist in-process. The hosting edge must still reject oversized
requests before proxying and provide a shared rate limiter because application counters reset on
restart and are not shared between workers.

## Payment and user-data boundary

- The checkout is a simulation. The UI is prefilled with `4111 1111 1111 1111`, a future expiry,
  and `123`; the API rejects every other otherwise-valid card number while `TEST_CARD_ONLY=1`.
- Do not market `PAYMENT_ADAPTER=visa` as a live payment integration. It targets a Visa sandbox and
  the current adapter sends a masked stand-in, not a token from a PCI-compliant card vault.
- Do not enable SMTP with real recipients for an open demo. If SMTP is intentionally enabled,
  production mode requires STARTTLS; use a restricted credential and a verified sender domain.
- `python -m seed.reset` writes a known demo shopper, synthetic address/order history, and a merchant
  key. Run it only for synthetic demo environments. The web process no longer seeds an empty
  database unless `AUTO_SEED_DEMO=1` is explicitly set.

## Hosting-edge controls

Time-box this gate to **30 minutes** for every deployment or configuration change:

1. Serve the frontend and API only over HTTPS; redirect HTTP at the edge and enable HSTS.
2. Serve only the compiled `web/dist` directory. Add response headers at the static host:
   `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and a restrictive
   `Permissions-Policy`.
3. Deliver the CSP from `web/index.html` as an HTTP header where possible. Keep scripts and API
   connections same-origin. Configure `frame-ancestors` with the exact merchant origins allowed to
   embed the storefront; do not set `X-Frame-Options: DENY`, because the widget intentionally uses
   an iframe.
4. Cap request bodies at 30 MiB, set upstream/read timeouts, and rate-limit session creation,
   onboarding, sign-in, agent turns, catalog/model operations, and bank-simulator routes.
5. Mount persistent private storage for the databases and signing key; take an encrypted backup and
   perform one restore rehearsal before using any non-disposable data.
6. Keep health checks on `/health`, but alert if `payment_ready` is false. Do not expose API docs.

## Release gate

Run from a clean clone using the lock files:

```powershell
uv sync --frozen --extra dev
npm --prefix web ci
.\.venv\Scripts\python.exe -m ruff check app agent merchant payments seed scripts tests
.\.venv\Scripts\python.exe -m pytest -q
npm --prefix web run build
npm --prefix web run test:e2e
npm --prefix web audit --omit=dev
gitleaks git . --redact
```

After deployment, exercise CORS from an allowed and a refused origin, confirm API docs return 404,
send an over-30-MiB request and expect 413, try a non-test Luhn-valid card and expect
`TEST_CARD_REQUIRED`, and run an external header/TLS scan against the real hostname. A local code
review cannot substitute for testing the deployed reverse proxy and static host.

## Prototype boundaries still blocking real production

- Merchant and consumer bearer credentials have no rotation workflow; browser credentials are kept
  in per-tab `sessionStorage`, not HttpOnly cookies.
- Rate limits are in-process, SQLite is single-host persistence, and there is no managed audit-log
  retention, alerting, disaster recovery, or multi-region strategy.
- Consumer registration is not email-verified and reports `EMAIL_TAKEN`; merchant onboarding has no
  business verification, invite, CAPTCHA, or abuse-review workflow.
- The bank/OTP service and payment authorization are simulations. There is no acquiring, capture,
  refund, chargeback, PCI DSS assessment, or production Visa certification.
- The application has not had an independent penetration test, deployed DAST scan, load test, or
  privacy/legal review.

These limits are acceptable for a synthetic public demo. They are a **no-go for real commerce**.
