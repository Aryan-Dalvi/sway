# Sway

Sway turns a skincare catalog into a storefront where shoppers can ask questions, compare products and complete checkout in one chat.

[Run locally](#run-locally) · [Deploy on Vercel](#deploy-on-vercel) · [Watch the demo](#watch-the-demo) · [Features](#features)

## Run locally

Use Git, [uv](https://docs.astral.sh/uv/getting-started/installation/), Python 3.11+ and Node.js 22.12+ with npm. The demo needs no OpenAI key or `.env` file.

**Terminal 1 · Install and start the API**

Start with a fresh clone. **Skip `seed.reset` on later runs.** It replaces both local databases with sample data for Mysa Skin.

```sh
git clone https://github.com/Aryan-Dalvi/sway.git
cd sway
npm --prefix web ci
uv run --frozen python -m seed.reset
uv run --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 · Start the storefront**

Open a second terminal in the `sway` directory.

```sh
cd web
npm exec -- vite --host 127.0.0.1 --port 5173
```

Open the [Mysa Skin storefront](http://127.0.0.1:5173/storefront?merchant=m_mysa). The [health check](http://127.0.0.1:5173/api/health) should report `demo` for AI and `simulator` for payments.

## Deploy on Vercel

1. Run FastAPI on a separate HTTPS host with private persistent storage for `var/`. Configure the [deployment settings](docs/deployment-security.md) and seed the demo once on that host.
2. Replace `BACKEND_HOST_HERE` in [web/vercel.json](web/vercel.json) with the API hostname, without `https://`. Commit the change. Import the repo into Vercel and set **Root Directory** to `web`.
3. Set the API’s `WEB_BASE_URL` and `CORS_ORIGINS` to the Vercel origin and `API_BASE_URL` to that origin plus `/api`. Restart the API and check `/api/health` on the deployed site.

The [Vercel walkthrough](docs/deploy-vercel.md) covers HTTPS tunnels and deployment checks. Use `DEMO_MODE=1` to skip paid model calls.

> [!IMPORTANT]
> Use synthetic data and the prefilled test card only. The payment simulator never charges a card. The optional VisaNet Connect adapter targets the sandbox.

## Watch the demo

https://github.com/user-attachments/assets/20304ec7-b4bd-40cd-a10d-9a947d63e624

[Watch One Chat in your browser](https://aryan-dalvi.github.io/sway/docs/media/sway-one-chat.mp4) · [MP4](docs/media/sway-one-chat.mp4) · [Film source and credits](launch/one-chat/README.md)

This 27-second animation follows a shopper from “A cleanser for dry skin?” to a confirmed S$34 order. It uses a simplified view of the demo and a simulated payment.

## Try it yourself

1. **Ask and compare.** In the [storefront](http://127.0.0.1:5173/storefront?merchant=m_mysa), ask “I have dry sensitive skin, what should I use?” Then send “Compare these” and choose a product.
2. **Sign in for checkout.** Use the sample account `demo@mysa.test` with password `mysa-demo-password` to load its saved delivery address. Your cart carries over.
3. **Confirm the order.** Select **Checkout**, keep the prefilled card, review the total and choose **Confirm & pay**. Enter `492118` at the simulated bank prompt. The receipt appears in the conversation.

To see the merchant side, open the [dashboard](http://127.0.0.1:5173/admin), select **I have a store key** and paste the key from `var/merchant-key.txt`. Keep that file private.

## Features

| Task | What Sway does |
| --- | --- |
| Set up a shop | [Merchant setup](http://127.0.0.1:5173/admin/setup) imports CSV, Excel or JSON catalogs. Review column mappings, rejected rows and product images before publishing. |
| Publish the storefront | Customize the logo and accent color. Share a hosted store or add the [chat widget](http://127.0.0.1:5173/widget-demo.html) to an existing site with one script tag. |
| Find the right product | Ask about skin type, ingredients or a routine. Compare prices, ratings and availability from the current store’s catalog. |
| Control spending | Set a spending limit and approve the exact cart, total and delivery address. The Trust Rail shows the checks behind each order. |
| Manage the store | Track sales, customers and product performance. The dashboard flags low stock, missing photos, abandoned carts and failed checkouts. |

[Widget screenshot](docs/screenshots/embedded-widget.png) · [Dashboard screenshot](docs/screenshots/merchant-dashboard.png)

## Development

The [React and TypeScript frontend](web/src/) talks to a [FastAPI service](app/) backed by SQLite. The [shopping agent](agent/) can use OpenAI to interpret questions. Product facts come from the [merchant catalog](merchant/). The [payment service](payments/) calculates totals, verifies signed approvals and creates orders without a model.

To enable live language features, set `DEMO_MODE=0` and `OPENAI_API_KEY` in a local `.env` using [.env.example](.env.example) as a reference. Model calls can incur charges.

Run the backend checks and frontend build from the repository root.

```sh
uv run --frozen --extra dev ruff check app agent merchant payments seed scripts tests
uv run --frozen --extra dev python -m pytest -q
npm --prefix web run build
```

[Architecture](docs/architecture-flowchart.md) · [API contracts](docs/contracts.md) · [Catalog imports](docs/catalog-ingestion.md) · [Merchant dashboard](docs/merchant-dashboard.md) · [Security](docs/security.md) · [Testing](docs/testing.md)
