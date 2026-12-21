# Sway

Sway turns a skincare catalog into a chat storefront. Shoppers can ask follow-up questions, compare products and try a simulated checkout in the same conversation.

## Watch the demo

Watch a shopper go from “A cleanser for dry skin?” to a confirmed S$34 order in this 27-second animation of the demo.

https://github.com/user-attachments/assets/20304ec7-b4bd-40cd-a10d-9a947d63e624

[Play in browser](https://aryan-dalvi.github.io/sway/docs/media/sway-one-chat.mp4) · [MP4](docs/media/sway-one-chat.mp4) · [Film source and credits](launch/one-chat/README.md)

## Choose a storefront

| [Add a widget to your website](#add-a-widget-to-your-website) | [Share a standalone storefront](#share-a-standalone-storefront) |
| --- | --- |
| Keep your current site. Add one script so shoppers can open a chat panel on the page. | Get a full-page shop with a link and QR code. No website or code editor required. |
| [![Sway chat and cart open over a sample retailer’s website](docs/screenshots/website-widget.jpg)](docs/screenshots/website-widget.jpg) | [![The same cleansers and cart on a standalone Mysa Skin page](docs/screenshots/hosted-storefront.jpg)](docs/screenshots/hosted-storefront.jpg) |

[Set up your store](#set-up-your-store) once to use either option or both. They share a catalog, branding and checkout. If you’ve already published, go to **Store setup → Go live** on your dashboard.

[Try the sample store](#try-the-sample-store) · [Features](#features) · [Self-host Sway](docs/run-sway.md)

> [!IMPORTANT]
> This prototype uses simulated payments. Use sample data and the prefilled test card only. No real card is charged.

## Try the sample store

Follow the [local setup guide](docs/run-sway.md#run-locally) to start Mysa Skin. No OpenAI key is needed. Ask “Which cleansers suit dry skin?” and then “Compare these.” Add a cleanser to the cart and [place a test order](docs/run-sway.md#try-a-test-order-with-mysa-skin) to see the confirmation, simulated bank check and receipt.

## Set up your store

Open your Sway homepage. If you need a public address for your store, follow the [hosting guide](docs/run-sway.md#host-a-demo-on-vercel).

1. Select **For merchants** (`/admin/setup` opens the setup screen directly). Enter your store name and business size, then click **Create my store**. Save the private key Sway shows once. Use **I have a store key** to sign in again.
2. Choose a color and optional logo under **Your shop**. In **Your catalog**, upload a CSV, XLSX or JSON file. Starting from scratch? Select **Download the Excel template**, replace the sample rows and upload the completed workbook. Each row needs a unique SKU, title, price, stock count and ingredients.
3. Review the column mappings and every page of products. Check any skipped rows and the proposed changes, then select **Publish agent**.
4. On the dashboard, select **Store setup** (the gear icon) and scroll to **Go live**. Both options are ready to copy.

### Add a widget to your website

Use this option if your site allows custom JavaScript. If it only accepts links, use the [standalone storefront](#share-a-standalone-storefront).

1. In **Go live → Website widget**, click **Copy**. The script includes your public merchant ID. Never paste your private store key into your website.
2. Paste it once in your site builder’s footer scripts field. If you edit HTML, place it just before `</body>` in your shared page template.
3. Publish your site and reload it. Click the bottom-right chat button. Your shop should open in a panel over the current page.

Your copied script will look like this example, with your Sway domain and merchant ID already filled in.

```html
<script src="https://sway.example.com/widget.js"
        data-merchant="m_example" data-position="bottom-right"></script>
```

To move the button, set `data-position="bottom-left"`. The widget uses Sway’s own catalog and cart. It does not sync with your site’s existing inventory or checkout.

### Share a standalone storefront

1. In **Go live → Hosted storefront**, click **Copy** to get your shop link. It looks like `https://sway.example.com/storefront?merchant=m_example`.
2. Open the link in a private browser window. Your branded shop should fill the page without asking for a store key.
3. Add the link to your social profile or a **Shop now** button, or send it directly. The QR code beside the link opens the same page on a phone.

### Check your storefront

Ask “What categories do you have?” Select **View** next to a category, add an item to the cart and check the price against your catalog. For later catalog uploads, review the proposed changes and select **Republish changes**. The script, link and QR code stay the same.

If you see `localhost` or `127.0.0.1` in the link or script, it’s for local testing. Ask the person hosting Sway to [configure the public address](docs/run-sway.md#host-a-demo-on-vercel) before sharing it.

## Features

- **Shopping assistant.** Ask about ingredients and skin types, or compare up to three products using the store’s prices, ratings and availability.
- **Routines.** Get a morning and evening plan. Sway numbers the recommended steps from 1 and lists any steps without a matching product separately.
- **Checkout.** Set a spending limit, review the exact cart and delivery address, and approve the total. Verification and the receipt stay in the conversation.
- **Catalog management.** Review [catalog imports](docs/catalog-ingestion.md#the-catalog-template) before publishing. Compare the [Sigi Skin sample workbooks](docs/catalog-ingestion.md#sample-workbooks) to see how to organize product data. To add photos to live products, upload a ZIP with filenames matching product names or SKUs.
- [**Merchant dashboard**](docs/screenshots/merchant-dashboard.png). Track revenue, orders and customers. See which products need restocking and which checkouts failed.

## For developers

The React storefront and merchant dashboard share a FastAPI service and SQLite storage. The assistant can use OpenAI for language tasks. The server prices the cart, verifies consent and creates the order without a model.

- [Run locally](docs/run-sway.md#run-locally) · [Run the test suites](docs/testing.md) · [Host a demo](docs/run-sway.md#host-a-demo-on-vercel)
- [Architecture](docs/architecture-flowchart.md) · [API contracts](docs/contracts.md) · [Tenant isolation](docs/security.md) · [Deployment checklist](docs/deployment-security.md)
- [Shopper and merchant journeys](docs/ux.md) · [Catalog imports](docs/catalog-ingestion.md) · [Dashboard metrics](docs/merchant-dashboard.md) · [Roadmap](docs/roadmap.md)
