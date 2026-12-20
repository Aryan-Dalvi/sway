# Run or host Sway

Sway runs one web app and one API for all merchants. If you already have a Sway address, [set up your store](../README.md#set-up-your-store) to get a widget, a standalone shop link or both.

- [Run locally](#run-locally) to try the Mysa Skin sample store on this computer.
- [Host a demo on Vercel](#host-a-demo-on-vercel) to give merchants a public Sway address.

Use sample data and the prefilled test card. The simulator never charges a card. The optional VisaNet Connect adapter targets the sandbox.

## Run locally

Use Git, [uv](https://docs.astral.sh/uv/getting-started/installation/), Python 3.11+ and Node.js 22.12+ with npm. The demo needs no OpenAI key or `.env` file.

In **terminal 1**, install dependencies and start the API in a fresh clone. Run `seed.reset` once. It replaces both local databases with Mysa Skin sample data.

```sh
git clone https://github.com/Aryan-Dalvi/sway.git
cd sway
npm --prefix web ci
uv run --frozen python -m seed.reset
WEB_BASE_URL=http://127.0.0.1:5173 uv run --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000
```

In **terminal 2**, start the web app from the `sway` directory.

```sh
cd web
API_PROXY_TARGET=http://127.0.0.1:8000 npm exec -- vite --host 127.0.0.1 --port 5173 --strictPort
```

Open [Store setup](http://127.0.0.1:5173/admin/setup) to create a shop, or compare the [widget demo](http://127.0.0.1:5173/widget-demo.html) and [standalone demo](http://127.0.0.1:5173/storefront?merchant=m_mysa). The [health check](http://127.0.0.1:5173/api/health) should report `demo` for AI and `simulator` for payments.

To test the widget on a second local site, put the following in the repository’s `.env` before starting the API. This example assumes your test site runs at `http://127.0.0.1:5199`.

```dotenv
WEB_BASE_URL=http://127.0.0.1:5173
CORS_ORIGINS=http://127.0.0.1:5173,http://127.0.0.1:5199
```

Use the generated script from **Store setup → Go live** on the second site. The [sample HTML](../web/public/widget-demo.html) shows where it goes. Keep the full URL in `src` when Sway runs on another domain.

## Try a test order with Mysa Skin

1. **Ask and compare.** In the [sample store](http://127.0.0.1:5173/storefront?merchant=m_mysa), ask “I have dry sensitive skin, what should I use?” Then send “Compare these” and choose a product.
2. **Sign in for checkout.** Use the sample account `demo@mysa.test` with password `mysa-demo-password` to load its saved delivery address. Your cart carries over.
3. **Confirm the order.** Select **Checkout**, keep the prefilled card, review the total and choose **Confirm & pay**. Enter `492118` at the simulated bank prompt. The receipt appears in the conversation.

To see the merchant side, open the [dashboard](http://127.0.0.1:5173/admin), select **I have a store key** and paste the key from `var/merchant-key.txt`. Keep that file private.

## Host a demo on Vercel

1. Run FastAPI on an HTTPS host with private storage for `var/`. Follow the [deployment checklist](deployment-security.md) and [Vercel walkthrough](deploy-vercel.md). Keep `DEMO_MODE=1` and `PAYMENT_ADAPTER=simulator` for a demo without model calls or real charges.
2. Replace `BACKEND_HOST_HERE` in [web/vercel.json](../web/vercel.json) with the API hostname. Commit the change and import the repo into Vercel with **Root Directory** set to `web`.
3. Set `WEB_BASE_URL` to the public Sway address, such as `https://sway.example.com`, and `API_BASE_URL` to that address plus `/api`. Sway uses `WEB_BASE_URL` to generate both the script and the shop link.
4. Include the Sway origin and each embedding site’s exact HTTPS origin in `CORS_ORIGINS` so the widget can load the merchant’s branding. If the Sway host restricts framing, allow those same sites to embed the storefront. Restart the API and check `/api/health` on the deployed site.
5. Give merchants the Sway home address. They can [create a store](../README.md#set-up-your-store) there. Test the generated widget on the merchant’s site and open the hosted URL in a separate browser.

If a generated URL contains `localhost` or `127.0.0.1`, it only works on the machine running Sway. Correct `WEB_BASE_URL`, restart the API and copy the updated link or script from **Go live**.

## Development and tests

The [React and TypeScript frontend](../web/src/) talks to a [FastAPI service](../app/) backed by SQLite. The [shopping agent](../agent/) can use OpenAI to interpret questions. Product facts come from the [merchant catalog](../merchant/). The [payment service](../payments/) calculates totals, verifies signed approvals and creates orders without a model.

To enable live language features, set `DEMO_MODE=0` and `OPENAI_API_KEY` in a local `.env` using [.env.example](../.env.example) as a reference. Model calls can incur charges.

Run the backend checks and frontend build from the repository root. For the full Playwright suite, follow the [browser test setup](testing.md#browser-tests). It uses dedicated sample databases and a local widget host.

```sh
uv run --frozen --extra dev ruff check app agent merchant payments seed scripts tests
uv run --frozen --extra dev python -m pytest -q
npm --prefix web run build
```

[Architecture](architecture-flowchart.md) · [API contracts](contracts.md) · [Catalog imports](catalog-ingestion.md) · [Merchant dashboard](merchant-dashboard.md) · [Security](security.md) · [Testing](testing.md)
