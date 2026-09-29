# HANDOFF — living project state

> Any window (Claude or Codex, any member's machine) reads this first at session start.
> Refresh it via the `HANDOFF` keyword (procedure in `prompts/handoff.md`): full rewrite,
> commit, push. The Decision log is the only append-only section.

## Snapshot

- **When:** **T+243:45** (Tue 8 Sep 2026, 14:45 SGT) · **Author:** Nam / Codex desktop
- **Git:** the verified implementation increment is **`4cd8242`** (`security: harden public demo
  deployment`); this handoff is its documentation-only successor. The earlier local architecture
  commit `550d62a` is preserved.
- **Verified now, not inherited:** **216 pytest pass** in 77.82 s; Ruff clean; TypeScript/Vite
  production build clean (1,604 modules); **27/27 Playwright pass** in 43.3 s; `git diff --check`
  clean. `npm audit` and `pip-audit` report no known vulnerable dependencies. Bandit reports zero
  high/medium findings. Gitleaks v8.30.1 scanned all **61 commits** and found no leak.
- **Deployment verdict:** suitable for a **public synthetic demo with simulated payments** only,
  after the provider checklist in `docs/deployment-security.md` is applied. It remains a no-go for
  real cardholder data, real commerce, or customer records.
- **Not verifiable without a URL/provider:** deployed TLS and proxy behavior, edge limits, static
  response headers, private persistent mounts/backups, and external DAST/header/TLS scans. Live
  OpenAI, Visa sandbox, and SMTP integrations were deliberately not exercised.
- **Local runtime posture:** a gitignored `.env` with local credentials exists. No value was printed
  or committed; tests and browser QA forced deterministic demo/simulator settings. API-credit spend
  for this hardening pass was **$0**.

### Event clock

The reconstructed event schedule ended on 30 Aug 2026. At T+243:45 there is no active hackathon
deadline to optimize against. `docs/timeline.md` and `docs/event.md` remain absent, so no organiser
fact beyond the historical handoff should be inferred.

## Project one-liner

**Sway** is a self-service conversational commerce platform for Visa's *“Conversational Commerce
Agents for Every Merchant”* problem statement. Any skincare merchant can register, turn a
CSV/XLSX/JSON catalog plus optional product images into a grounded hosted storefront or one-line
widget, and operate the result through a tenant-scoped CRM. Shoppers discover, compare, set a
spending limit, review a server-priced cart, consent, complete issuer-style OTP verification, and
receive an auditable receipt without leaving the experience.

Payments default to a clearly labelled simulator—**no real card is charged**; OTP `492118`. An
optional VisaNet Connect sandbox adapter exists behind `PAYMENT_ADAPTER=visa` but is not configured
or live-verified on this machine. The payment path is deterministic, Ed25519-signed and TAP-shaped;
the model never calculates prices, authorizes payments or creates orders.

## Direction & why

Direction **A** from `docs/brief.md` §4 remains shipped: one complete discover → decide → pay
thread, plus merchant self-service and post-launch CRM. Cross-merchant concierge was rejected to
avoid basket splitting and settlement; voice-first was rejected as fragile in a noisy venue.

Scope remains one category (**skincare**) with `agent/packs/skincare.json` as the only populated
pack. Mysa Skin is the seeded demonstration merchant, not a hardcoded tenant.

The governing rule remains: **facts travel through deterministic code; only phrasing travels
through a model; no model runs from cart creation downward.** The CRM extends the same rule by
rejecting model rewrites that introduce any figure not present in the deterministic report.

## Stack & repo map

Python 3.11+ / FastAPI / SQLite · React 19 / Vite / TypeScript · `uv` / `pyproject.toml`.

| Path | What |
|---|---|
| `app/` | FastAPI entrypoint and settings; mounts agent, merchant, catalog, consumer, bank, pay and trust routers |
| `agent/` | Orchestration, interpreter, recommender, adviser, Guardian and the skincare category pack |
| `merchant/` | Registry, consumer identity, catalog parsing/mapping/cleaning, diagnostics, image ZIP handling, template export, search, **and `insights.py` / `insights_summary.py` (the CRM)** |
| `payments/` | Server-priced cart, mandates, mock issuer/ACS, **`visa_client.py` (real VisaNet Connect adapter)**, Ed25519 signing, authorization and trust log |
| `web/src/features/` | Landing, shopper/storefront and merchant surfaces (`MerchantAdmin` = onboarding, `MerchantDashboard` = CRM) |
| `web/public/` | Embeddable `widget.js`, widget demo, product media and the official local Visa Brand Mark |
| `seed/`, `scripts/`, `tests/` | Deterministic reset/seed, **`demo_history.py`**, local runners and regression suites |
| `demo-site/` | Standalone mock merchant website with the live Sway widget tag; still targets local port 5173 |
| `docs/screenshots/` | Three live product captures embedded by README |
| `outputs/` | Submission/video assets, including `sway-video-thumbnail.png` |
| `outputs/01a04c55-.../` | Three tracked workbooks: `skincare-catalog-template.xlsx`, `sigi-skin-unclean-catalog.xlsx`, clean control `sigi-skin-clean-control.xlsx` |
| `var/` | Local databases, generated merchant key and Ed25519 key; gitignored |

Primary local surfaces: `/storefront?merchant=<id>`, `/admin` (CRM dashboard), `/admin/setup`
(onboarding), `/widget-demo.html`, and the widget snippet generated in setup. No hosted product URL
is recorded. Public source: `https://github.com/Aryan-Dalvi/lifehack-2026`.

## State

### Done and verified at implementation commit `4cd8242`

- **Merchant platform:** self-service registration, remembered-store gate, tenant-scoped setup,
  canonical workbook download, CSV/XLSX/JSON staging, deterministic mappings and diagnostics,
  optional image ZIPs, publishing, branding, hosted storefront and one-line widget.
- **Merchant CRM:** `/admin` is the live dashboard; `/admin/setup` is onboarding. Revenue,
  customers, orders, conversion, forecast, tasks and product management are computed from that
  merchant's live rows. Numeric model rewrites are rejected if they introduce a new figure.
- **Shopper journey:** anonymous browsing and category tables, general questions, grounded
  recommendations, routines, details and comparison; persistent cart; optional spend limit;
  test-card-only simulated checkout with only brand/last-four metadata retained; address creation;
  exact consent; OTP; authorization; receipt and optional SMTP/demo-outbox delivery.
- **Trust and payment:** server pricing, AP2-shaped signed mandates, cart/address binding,
  issuer-style single-use token, TAP-shaped HTTP signature verification, idempotency/replay
  protection, persistent Trust Rail, safe simulator by default and optional VisaNet Connect adapter.
- **Isolation and security:** merchant, consumer and session credentials are separate; catalog,
  products, carts, receipts, bank challenges/tokens and dashboard data are tenant/session scoped;
  production startup fails closed on unsafe host/origin/TLS/demo settings; body limits, security
  headers, narrow CORS, public/model throttles, single-use issuer challenges and 12-hour sessions are
  regression-tested. Browser bearer credentials now expire with the tab.
- **Widget:** cross-origin branded launcher, lazy iframe, backdrop and keyboard closing, duplicate
  protection, mobile full-bleed layout and failure fallback. `demo-site/index.html` is a standalone
  merchant host for it.
- **Release presentation:** expanded product README, three live screenshots, video thumbnail,
  standalone demo site, official Visa Brand Mark, and corrected `/agent/confirm` contract.
- **Verification at this handoff:** 216 pytest, Ruff, TypeScript/Vite build, 27 Playwright specs,
  dependency audits, Bandit and full-history Gitleaks all green at their documented thresholds.

### In progress / working tree

- No tracked implementation is in progress after this documentation-only handoff commit.
- Gitignored local QA artifacts and `.agents/` are tooling/configuration, not release content.
- `origin/aryan/crm-dashboard` is fully merged into `main`; the remote branch is now historical.
- `origin/codex/catalog-cleaner-agent` remains unmerged and uniquely carries
  `docs/task3-sample-data.md`; decide whether that provenance is worth recovering before deleting it.

### Open defects and release risks

- **P0 — submission evidence absent after the lock.** No Devpost URL/status or actual video URL is
  recorded. `outputs/sway-video-thumbnail.png` proves only that a thumbnail exists. A human must
  confirm the submission was accepted and archive the links.
- **P0 — no deployed hostname was provided.** Repository-level checks cannot certify TLS,
  reverse-proxy headers, edge limits, static-host headers, storage exposure, backups, or deployed
  behavior. Apply and verify `docs/deployment-security.md` against the real URL before launch.
- **P0 — real commerce remains out of scope.** The bank/OTP and authorization paths are simulations;
  there is no PCI-compliant vault, acquiring/capture/refund flow, production Visa certification,
  privacy/legal review, or independent penetration test.
- **P1 — release hygiene is not complete.** Full-history secret scanning is now clean, but no
  `LICENSE`/`LICENCE` file, release tag, external DAST scan, load test, or restore rehearsal exists.
- **P2 — live integrations remain unproved.** Local OpenAI mode is enabled with `gpt-4.1`, but was
  not exercised in this refresh. Visa configuration is incomplete and the adapter has only
  unit/mock coverage. SMTP is unconfigured; receipts go to the demo outbox.
- **P2 — coordination documents remain absent.** `docs/tasks.md`, `docs/timeline.md`,
  `docs/event.md`, `docs/team.md` and `docs/agent-workflow.md` were deleted earlier. The handoff is
  the only live coordination record and organiser facts are not independently transcribed.
- **Known prototype trade-offs:** in-process throttles, SQLite, seven-day non-rotating consumer
  tokens, no merchant-key rotation, bearer credentials accessible to same-origin JavaScript,
  registration email-existence disclosure, and no business/email verification or CAPTCHA. See
  `docs/security.md`.

### Branches and authorship

| Branch | State |
|---|---|
| `main` implementation @ `4cd8242` | hardened synthetic-demo release; all recorded gates green |
| `origin/aryan/crm-dashboard` | merged into `main`; safe to archive after team confirmation |
| `origin/codex/catalog-cleaner-agent` @ `8ccd879` | unmerged; provenance doc may still be unique |

`git shortlog` on `origin/main`: Nam Nguyen 38 · Aryan 30 across two identities · Glen Han 11
across two identities.

## Decision log
- 2026-08-29 · Workspace created; dual-AI protocol (CLAUDE.md/AGENTS.md + prompts/) adopted.
- 2026-08-29 T+0:45 · **PS allocated: Visa — Conversational Commerce Agents for Every Merchant.**
- 2026-08-29 T+0:45 · KICKOFF recommends **Direction A**; MVP = discover→decide→pay in one thread by
  T+8; differentiator = TAP-shaped signatures + AP2-shaped mandate chain + a live declined
  over-budget purchase. *Recommendation only — the huddle decides.*
- 2026-08-29 T+0:45 · **Assumption A1: no real Visa sandbox** (portal needs project approval); we
  simulate and say so openly. Mentor question filed to check for on-site keys.
- 2026-08-29 T+0:45 · Architecture: single process / three routers, not three services — demo
  restartability beats microservice purity here.
- 2026-08-29 T+1:15 · **Revision 2, three changes** (Aryan's call, pending huddle):
  (a) consumer UX specified as plates C1–C8, with the spend-limit control in the greeting doubling
  as the Intent Mandate; (b) merchant onboarding cut from a 5-screen wizard to 3 sections on one
  page with a live preview; (c) `agent/` split into an orchestrator + 5 specialists with typed hops
  and a **Guardian** validator, packs instantiated per session so the wrong category's vocabulary is
  never in the context window. Net **+3 person-hours** (~50 → ~53 h).
- 2026-08-29 T+1:15 · Design rule adopted: **facts travel through code, only phrasing travels
  through a model; no model at all from the cart downward.** This is also the answer to "what if the
  AI hallucinates a price?" — it never touches one.
- 2026-08-29 T+1:15 · Cart builder moves from `agent/` to `payments/`; Guardian stays in `agent/`
  (one owner, one interface) and emits through Y4's existing trust bus — no contract change to
  `/trust/events`.
- 2026-08-29 T+1:45 · **Revision 3, four changes** (Aryan's call, pending huddle):
  (a) **5-star ratings** on every option, with the count beside the average;
  (b) **progressive disclosure** — minimal card → hover/focus/tap preview (≤4 salient features) →
  full spec table only on Compare; (c) **the issuer authenticates every purchase** — a mock ACS
  mints a single-use token bound to cart hash + amount + merchant, and `/pay/authorize` refuses
  without one; (d) **default shipping address** on the confirmation, ordered ship-to-first like a
  real checkout. Plates renumbered **C1–C9** (consent C5→C6, declined C8→C9).
- 2026-08-29 T+1:45 · **Assumption A6: ratings are a catalog field**, ingested from the merchant's
  feed and cached, with an enrichment hook that runs **at ingest only**. No rating is ever fetched
  at query time — a demo that needs venue wifi at 12:30 Sunday is a demo that fails. If a mentor
  offers a ratings API, it plugs into the hook.
- 2026-08-29 T+1:45 · **Real WebAuthn is cut** (−1.5 h) and replaced by the issuer token: a passkey
  proves the *device* is present, an issuer token proves the *bank* authenticated the cardholder for
  this amount. **Cross-merchant search also cut** (−1.25 h). Net +1 h → ~56 h, **buffer exhausted**.
- 2026-08-29 T+1:45 · The **shipping address is inside the signed `cart_hash`**, so an agent cannot
  redirect goods after consent — `SHIPPING_ADDRESS_MISMATCH`. Three refusals are now rehearsable:
  over-limit, replayed bank token, cart-or-address edited after approval.
- 2026-08-29 T+2:35 · **`docs/agent-workflow.md` added** — the flow as 22 steps across 6 phases,
  each with exact input, output, typed tool list, Guardian checks, failure codes and budgets.
  Pins two things that were only implied: Discovery/Comparison use **forced tool choice with strict
  schemas** (so "may emit only a query" is a mechanism, not an instruction), and **DEMO_MODE may
  stub language but never enforcement** — all four Guardian checks and all twelve authorize checks
  run with the network unplugged.
- 2026-08-29 T+2:35 · Module ownership closed: `/consumer/*` is Aryan's code in
  `merchant/consumer.py`; `/bank/*` is Y4's in `payments/` **with its own store** — the ACS has to
  be able to refuse us, or refusals R2/R3 are self-inflicted and prove nothing. Five routers, three
  modules.
- 2026-08-29 T+2:35 · ⚠️ **HANDOFF truth-check: the repo shows no huddle and no code at T+2:35.**
  All 35 tasks `todo`, `team.md` still has 4 `_fill_` placeholders, only branch is `main`. Planning
  is ~2 h ahead of the build; the build is ~1.5 h behind the timeline. Recorded here because the
  next window must not mistake a well-documented plan for progress.
- 2026-08-29 T+3:04 (Nam Nguyen) · **`docs/architecture-flowchart.md` added** — a detailed MVP
  decision aid narrowing the visible category to skincare-only, reducing the LLM topology to one
  required + one optional call, and formalizing the optional/versioned session spending-limit as a
  superseding Intent Mandate. Explicitly marked as a draft team decision aid, not a frozen contract;
  lists its own contract deltas still owed to `contracts.md` and a huddle freeze checklist (§16).
- 2026-08-29 T+3:15–3:42 (Aryan, Nam Nguyen) · **Cleanup pass deleted `samples/`,
  `docs/timeline.md`, `.claude/skills/lifehack-kickoff/`, `docs/agent-workflow.md`,
  `docs/event.md`, `docs/tasks.md`, `docs/team.md`.** No commit message states a reason. Net effect:
  the repo now has no task board, no team roster, no transcribed judging criteria, and no
  step-by-step agent spec. `README.md`/`AGENTS.md` still reference several of these paths and are
  now stale. **Flagged, not reversed** — this may be intentional; get it confirmed verbally before
  the next huddle so the next window isn't rebuilding files someone meant to retire.
- 2026-08-29 T+3:47 (Claude Code / Aryan) · Removed redundant `docs/research/.gitkeep` (dir was
  already non-empty). Refreshed this handoff to record the architecture doc and the deletions above.
- 2026-08-29 T+12:15 · **Handoff truth-check against real code** (previous refresh was T+3:47 and
  nine hours stale). Verified by running, not reading: API boots, `GET /health` → 200
  `{"status":"ok","category":"skincare","payment_mode":"simulator"}`; seven routers mounted
  (agent, merchant, catalog, consumer, bank, pay, trust).
- 2026-08-29 T+12:15 · ⚠️ **`.env` is missing on Aryan's machine**, so settings resolve to
  `demo_mode: True` — the live-LLM path is inert here and the agent runs deterministic-only.
  `var/` still holds `sway.db`, `issuer.db` and `agent-ed25519.pem` from 17:34, so only the key
  is absent. Restore before any live-model demo or test.
- 2026-08-29 T+12:15 · Model discrepancy logged: `app/settings` defaults to **`gpt-5-mini`**,
  `.env.example` says **`gpt-4.1`**, and the T+7:42 test pass ran **`gpt-4.1`**. Whichever we demo
  on is the one that must be re-tested — the 56-case pass does not transfer between models.
- 2026-08-29 T+12:15 · ⚠️ **Five docs were deleted from `main`** — `tasks.md`, `event.md` and
  `agent-workflow.md` in `29e1c20 "Clean up files"`, `timeline.md` in `c61c640`, `team.md` in
  `aecd5d2`. That removed the task board, the timeline with its checkpoints and slip rules, and the
  verified event facts. **The deadlines are restated in this file because it is now the only place
  they live.** Recover with `git checkout 29e1c20^ -- docs/tasks.md docs/event.md docs/agent-workflow.md`.
- 2026-08-30 T+13:37 · `80bc6ac` replaced AI column mapping with a canonical Excel template and
  deterministic aliases; image ZIP uploads now enter the live catalog immediately and are only
  public when attached to a published product.
- 2026-08-30 T+13:47 · `834a8c7` placed the template, unclean SIGI Skin sample and cleaned control
  workbook on `main` and pushed them to `origin/main`.
- 2026-08-30 T+13:52 · Fresh handoff gate: health 200, **115 pytest pass**, TypeScript and clean-path
  Vite production build pass; Ruff is red on one unused test import. `.env` remains absent, so no
  model call or API-credit spend occurred. Repo visibility could not be independently verified.
- 2026-08-30 T+14:01 · Concurrent `7f6f860` removed obsolete pre-event and AI-setup material from
  `README.md`. The handoff commit was rebased onto it without conflict; no teammate work was lost.
- 2026-08-30 T+14:20 (Nam Nguyen) · **`5934226` makes Sway genuinely multi-tenant**: any merchant
  can sign up, `GET /merchant/me` resolves a store from its API key, and `catalog_search` now
  *requires* a `merchant_id` instead of defaulting to `m_mysa`. The single-merchant assumption is
  formally dead — new code must resolve the caller, never assume Mysa.
- 2026-08-30 T+14:30 · **`c4a270c` adds a real VisaNet Connect authorization adapter**, superseding
  Assumption A1. Authorization only (no capture/refund/void — those need acquirer pre-approval we
  do not have), mutual TLS + Basic auth + JWE. **`PAYMENT_ADAPTER` defaults to `simulator` on
  purpose**: an unreachable or misconfigured sandbox must never silently become the demo's payment
  path. The request body is best-effort against Visa's schema; `_build_body` is the one place to
  correct if a live call is schema-rejected rather than declined.
- 2026-08-30 T+14:35 · `835d1f9` trimmed `CLAUDE.md`: the session-start ritual no longer asks a
  window to state its T+ time or announce which window it is, and the `KICKOFF` row is gone (the
  skill was deleted at T+3:15). `git pull` + read HANDOFF/log/tasks remains step 1.
- 2026-08-30 T+15:00 (Claude Code / Aryan) · **Merchant CRM dashboard built on
  `aryan/crm-dashboard`** (`7ca79b8`, pushed, unmerged). `/admin` is the dashboard, `/admin/setup`
  is onboarding. Design decision: **the dashboard reads live rows and computes on every request** —
  no metrics table, no cache — so a checkout completed during judging visibly moves the merchant's
  numbers, and there is no second copy of the truth to drift. The summary panel extends the
  facts-through-code rule with a numeric guardrail: a model rewrite is rejected unless every figure
  in it is one it was handed.
- 2026-08-30 T+15:00 · `seed/demo_history.py` adopted: a fresh database has no trading history, so
  the demo merchant would open on a wall of zeroes. The history is deterministic (same numbers in
  rehearsal and on stage), **inert** (historic sessions carry no token hash, so none can be resumed
  or spent against), and written once. Shaped so customers grow 10→14 while revenue slips ~9% —
  the pattern a dashboard exists to make visible.
- 2026-08-30 T+15:00 · Three assertions in `test_api_flow.py` used a global `COUNT(*) FROM orders
  == 0` as a proxy for "this flow created no order". Seeded history broke the shortcut; they now
  assert the real claim, scoped to the session under test. The pre-existing `F401` was also cleared.
- 2026-08-30 T+15:00 · ⚠️ **`joserfc` is a new hard dependency** (Visa adapter). Without it the
  whole pytest suite fails at *collection* with 9 import errors, which reads like a broken repo
  rather than a missing package. Anyone pulling `main` must reinstall dependencies.
- 2026-08-30 T+15:28 · The CRM dashboard was integrated into `main` (`9abc155`) and its live,
  tenant-scoped routes became the canonical `/admin` experience.
- 2026-08-30 T+15:58–16:17 · Tenant-scoped product management, table controls and their regression
  tests landed (`a30ec21`…`954ca9a`).
- 2026-08-30 T+17:04 · Shopper checkout expanded (`8830278`) with real card entry while retaining
  only brand/last-four metadata, emailed or demo-outbox receipts, a browsable catalog and merchant
  logo support.
- 2026-08-30 T+17:40 · One-click demo/remembered-store access was added to the admin gate
  (`3a6fa81`). It is a demo convenience and must be disabled before serving real merchant data.
- 2026-08-30 T+18:26 · The embeddable widget gained cross-origin, mobile and merchant-brand fixes
  (`717d7be`).
- 2026-08-30 T+22:11–22:20 · Shopper UX merges and an honest empty-store state removed the last
  hardcoded Mysa presentation (`d3b24da`, `51f90ab`, `462cf0d`).
- 2026-08-30 T+23:08–23:41 · The `/agent/confirm` `cart_id` contract was corrected, the header's
  switch-store control was aligned, and the placeholder card mark was replaced with the official
  local Visa Brand Mark (`6eeb841`, `cd254a7`, `65a4188`).
- 2026-08-30 T+24:03–24:28 · Submission presentation assets landed: video thumbnail, expanded
  README, standalone demo site and three live screenshots (`f3e0922`…`ae6b781`). No Devpost or
  actual video URL was recorded with them.
- 2026-08-30 T+27:30 · Handoff truth gate: 210 pytest, Ruff, TypeScript and Vite production build
  are green; public repository access is independently verified. Current E2E, live integrations,
  hosted deployment and submission acceptance remain unverified.
- 2026-09-08 T+243:45 · **Recommendation:** approve only a synthetic public demo after the hosting
  checklist is applied; real commerce remains a no-go. Production settings now fail closed, the
  demo accepts only a test PAN, issuer artifacts bind to the requesting session, and the current
  dependency/code/history/browser gates are green (`4cd8242`). The team, especially Y4, makes the
  final deployment decision.

## How to run & test

```bash
git clone git@github.com:Aryan-Dalvi/lifehack-2026.git
cd lifehack-2026
python3 -m venv .venv
./.venv/bin/python -m pip install -e ".[dev]"
npm --prefix web ci

# Safest deterministic demo posture: omit .env, or set DEMO_MODE=1 and
# PAYMENT_ADAPTER=simulator before starting.
./.venv/bin/python -m seed.reset
./.venv/bin/python -m scripts.dev
```

Primary surfaces are `http://localhost:5173/`, `/storefront?merchant=m_mysa`, `/admin`,
`/admin/setup`, `/widget-demo.html`, and API docs at `http://127.0.0.1:8000/docs`. The seeded
issuer OTP is **`492118`**. `demo-site/index.html` may be served from a second origin to exercise the
widget. API docs are local/test-only and are disabled by default in the committed settings.

```bash
# Fast local gate
./.venv/bin/python -m ruff check app agent merchant payments seed scripts tests
./.venv/bin/python -m pytest -q
npm --prefix web run build

# Full browser gate: start the app first, then run in a second shell.
npm --prefix web run test:e2e
```

Current gate on Windows: **216 pytest pass**; Ruff and TypeScript/Vite production build clean;
**27/27 Playwright pass** with Microsoft Edge. Security release commands and provider checks are in
`docs/deployment-security.md`. Use a fresh synthetic database for E2E because the journeys create
merchants, carts, challenges, tokens, and orders.

## Env & secrets

Names only. Values belong in a local, gitignored `.env`; never commit or print them.

Named in `.env.example`: `DEPLOYMENT_ENV`, `ALLOWED_HOSTS`, `CORS_ORIGINS`, `HTTPS_ONLY`,
`API_DOCS_ENABLED`, `MAX_REQUEST_BODY_BYTES`, `AUTO_SEED_DEMO`, `TEST_CARD_ONLY`,
`OPENAI_API_KEY`, `OPENAI_MODEL`, `DEMO_MODE`, `DEMO_MERCHANT_KEY`,
`DEMO_CONSUMER_PASSWORD`, `PAYMENT_ADAPTER`, `VISA_API_BASE_URL`, `VISA_ENDPOINT_PATH`,
`VISA_SSL_CERT_PATH`, `VISA_SSL_PRIVATE_KEY_PATH`, `VISA_CA_BUNDLE_PATH`, `VISA_API_USERNAME`,
`VISA_API_PASSWORD`, `VISA_MLE_KEY_ID`, `VISA_MLE_PRIVATE_KEY_PATH`,
`VISA_MLE_ENCRYPT_CERT_PATH`, `VISA_CLIENT_ID`, `DEMO_LOGIN_ENABLED`, `DEMO_MERCHANT_ID`,
`SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_STARTTLS`,
`RECEIPT_FROM_EMAIL`, and `RECEIPT_FROM_NAME`.

Also accepted by the app or development tooling: `DATABASE_PATH`, `ISSUER_DATABASE_PATH`,
`AGENT_PRIVATE_KEY_PATH`, `AGENT_KID`, `SIGNATURE_ENFORCE`, `API_BASE_URL`,
`CATALOG_IMAGE_BASE_URL`, `WEB_BASE_URL`, `MERCHANT_HARD_CEILING_CENTS`,
`RECEIPT_OUTBOX_PATH`, `VITE_API_BASE`, `API_PROXY_TARGET`, `WEB_PORT`, and
`PLAYWRIGHT_BASE_URL`.

The shared OpenAI key comes from the team group chat. Visa sandbox credentials and certificates are
secrets of the same class; obtain them from the Visa portal and keep certificate/key files outside
Git. SMTP credentials come from the selected mail provider. Signing material defaults to
gitignored `var/agent-ed25519.pem`; reset emits a demo merchant key into gitignored
`var/merchant-key.txt`.

Safe local inspection confirmed only that a gitignored `.env` with local credentials exists; no
value was printed. Pytest and browser QA overrode it with deterministic demo/simulator settings.
Starting the app with a local live-model configuration can make paid calls. A hosted instance must
use the exact production boundary in `docs/deployment-security.md`; full-history scanning is clean
at 61 commits but must remain a release gate.

## API credit spend

- **2026-09-29 live API checks:** a direct `gpt-4.1` Responses API request used 12 input tokens
  and 2 output tokens, and one additional app-level interpreter request returned
  `source=openai_responses` (its wrapper does not expose token usage). The provider accepted the
  configured key for both requests; exact account billing was not independently checked.
- **No model API calls were made during this security pass. Spend: $0.** Tests were hermetic.
- The previous estimate of **well under $5 of the $50 grant** is stale and unverified against the
  provider dashboard. Actual spend and remaining demo reserve are unknown.
- A human with provider-account access must check the dashboard and record the actual total before
  another live-model run.

## Next 3 actions

At **T+243:45** the event timeline is over. These are recommendations; the team and Y4 decide.

1. **Time-box 30 min — configure a synthetic-demo host** *(owner: infra/Y4)*. Use one HTTPS origin,
   the production environment block in `docs/deployment-security.md`, private persistent storage,
   and provider-managed secrets. Serve only `web/dist`; never expose the repository root.
2. **Time-box 20 min after a URL exists — verify the edge** *(owner: test/infra)*. Confirm HTTP→HTTPS,
   HSTS/CSP/security headers, exact CORS allow/refuse behavior, API-doc 404, request-size rejection,
   rate limiting and no access to `.env`, `var/`, `visa/`, source maps, or backups. Run an external
   TLS/header and DAST scan against that hostname.
3. **Time-box 60 min — record the launch decision and evidence** *(owner: team lead/Y4)*. Archive the
   URL and scan output, rehearse a backup restore, document the provider proxy-header trust range,
   and state “synthetic demo only.” If real users, real records, or real payments are required, stop
   and plan the production-security backlog before launch.

## Open questions

- Was the Devpost entry accepted? What are its public URL, actual video URL and submission time?
- What hostname and hosting provider will be used, and who owns the post-deployment edge scan?
- Is the intended launch strictly synthetic, or will it accept real customer/merchant data? The
  latter is blocked by the documented prototype boundaries.
- Did the team intentionally ship without a `LICENSE` file or release tag?
- Has anyone run the Visa adapter against the real sandbox, or only its unit/mock coverage? Will
  any further demo use the proven simulator or attempt the unproved live path?
- What is the actual OpenAI spend and remaining reserve? Is `gpt-4.1` the frozen demo model?
- Is there a hosted product URL, or is the deliverable intentionally local plus public source?
- Were the task board, timeline, event facts, roster and agent workflow deleted deliberately? If
  yes, where does the live submission checklist live now?
- Does `docs/task3-sample-data.md` on `origin/codex/catalog-cleaner-agent` hold provenance worth
  recovering before that branch is retired?
- Should local `.agents/` remain untracked, or is any part of it intended as team-owned workflow?
