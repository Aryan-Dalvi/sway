# Demo deployment: web on Vercel, API on a home PC

Last verified: **2026-09-29**. Synthetic demo with simulated payments only — see
`docs/deployment-security.md` for why this is not a real-commerce deployment.

```
browser ──► https://<app>.vercel.app  (static web/dist)
               │  /api/*  (Vercel rewrite, server-side)
               ▼
           https://<backend-host>     (Tailscale Funnel or Cloudflare Tunnel)
               ▼
           uvicorn 127.0.0.1:8000 on the backend PC
```

The browser only ever talks to the Vercel origin. That keeps the CSP (`connect-src 'self'`),
`/api/...` image URLs and `widget.js` working unchanged, and needs no CORS for the app itself.

## 1. Backend PC

```bash
git clone https://github.com/Aryan-Dalvi/sway; cd sway
uv sync --frozen
```

Create `.env` (never commit it):

```dotenv
DEPLOYMENT_ENV=production
DEMO_MODE=0
OPENAI_API_KEY=<from the team chat>
OPENAI_MODEL=gpt-4.1
PAYMENT_ADAPTER=simulator
TEST_CARD_ONLY=1
DEMO_LOGIN_ENABLED=0
AUTO_SEED_DEMO=0
API_DOCS_ENABLED=0
HTTPS_ONLY=1
WEB_BASE_URL=https://<app>.vercel.app
API_BASE_URL=https://<app>.vercel.app/api
ALLOWED_HOSTS=<backend-host>
CORS_ORIGINS=https://<app>.vercel.app
```

`CORS_ORIGINS` only matters for third-party sites embedding `widget.js`; add each one's exact
https origin. `DEMO_MODE=0` + `OPENAI_API_KEY` is what turns the AI on; with `DEMO_MODE=1` (or no
key) every reply is a template and no model is called. The URL is public, so set a spend cap on
the key first.

```bash
uv run python -m seed.reset    # prints the Mysa merchant key; keep it
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Always go through `uv run` (or activate `.venv`): a bare `python` from conda/system has no
FastAPI and fails with `ModuleNotFoundError: No module named 'fastapi'`.

Bind to `127.0.0.1`, not `0.0.0.0`: the tunnel is the only way in, and uvicorn trusts
`X-Forwarded-Proto` only from loopback — which is what makes `HTTPS_ONLY=1` work.

## 2. Public HTTPS for the API (pick one)

- **Tailscale Funnel** (stable free hostname): install Tailscale, sign in, then
  `tailscale funnel --bg 8000`. Hostname is `<pc>.<tailnet>.ts.net`.
- **Cloudflare quick tunnel** (no account, URL changes every restart):
  `cloudflared tunnel --url http://127.0.0.1:8000`. Every new URL means editing
  `ALLOWED_HOSTS` and `web/vercel.json` and redeploying.
- A named Cloudflare Tunnel on your own domain is the stable version of the second option.

Check: `curl https://<backend-host>/health` → `"status":"ok"`, `"payment_ready":true` and
`"ai_mode":"live"`. `"ai_mode":"demo"` means the model is switched off (see `.env` above);
uvicorn also prints the AI mode at startup.
A `400 Invalid host header` means `ALLOWED_HOSTS` does not match the hostname the tunnel sends.
A redirect loop means the tunnel is not sending `X-Forwarded-Proto: https`.

Keep the PC awake (power plan: never sleep) and both processes running for the whole demo.

## 3. Vercel

1. Replace `BACKEND_HOST_HERE` in `web/vercel.json` with `<backend-host>` and commit.
2. Vercel → New Project → import the repo → **Root Directory: `web`**. Framework, build
   command and output directory come from `vercel.json`. No env vars needed.
3. Deploy, then put the resulting `https://<app>.vercel.app` into the backend `.env`
   (`WEB_BASE_URL`, `API_BASE_URL`, `CORS_ORIGINS`) and restart uvicorn.

## 4. Smoke test the live URL (10 min)

- `https://<app>.vercel.app/api/health` → ok; `/api/docs` → 404.
- Deep links load directly (not 404): `/admin`, `/admin/setup`, `/storefront?merchant=m_mysa`,
  `/widget-demo.html`.
- Shopper: chat → add to cart → checkout with `4111 1111 1111 1111`, OTP `492118` → receipt.
- Merchant: `/admin` → "I have a store key" → paste the key from `seed.reset` → dashboard.
  (One-click "Open the demo store" is disabled in production mode by design.)
- Upload the sample catalog workbook in `/admin/setup`; if a large image ZIP fails through
  Vercel's proxy, demo with a smaller ZIP.

## Known demo limits

- Rate limits are per client IP, and behind Vercel every visitor shares Vercel's egress IPs:
  ~60 chat turns / 5 min across the whole audience. Fine for a judging table, not a crowd.
- Data lives in `var/` on the backend PC. Re-run `seed.reset` to restore a clean demo.
