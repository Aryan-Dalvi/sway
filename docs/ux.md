# Shopper and merchant journeys

The [wireframes](wireframes.html) follow a simulated purchase at Mysa Skin and the
merchant setup behind it. Open the HTML file locally to view the layouts. For the
running interface, follow [Run Sway](run-sway.md).

## Shopping

| Step | What the shopper sees | Relevant implementation |
| --- | --- | --- |
| C1 · Entry | A [widget](screenshots/website-widget.jpg) over an existing site or the [standalone shop](screenshots/hosted-storefront.jpg) | [Widget launcher](../web/public/widget.js) |
| C2 · Conversation | A question field, category browsing and an optional spending limit | [Shopper app](../web/src/features/shopper/ShopperApp.tsx) |
| C3 · Results | Product name, image, price, stock controls and a rating with its count when available | [Product card](../web/src/features/shopper/ProductCard.tsx) |
| C4 · Details | Catalog description, ingredients and available product attributes | [Detail view](../web/src/features/shopper/ProductDetailModal.tsx) |
| C5 · Comparison | Two or three products side by side using the same dimensions | [Comparison drawer](../web/src/features/shopper/ComparisonDrawer.tsx) |
| C6 · Review | Delivery address, items, masked test card, optional receipt address and total | [Checkout sheets](../web/src/features/shopper/CheckoutSheets.tsx) |
| C7 · Verification | Simulated issuer, purchase amount, demo code and a way back to the preview | [Checkout sheets](../web/src/features/shopper/CheckoutSheets.tsx) |
| C8 · Receipt | Confirmed amount, order details, verification evidence and email delivery status | [Payment service](../payments/service.py) |
| C9 · Decline | Reason the purchase stopped and options to revise the basket or limit | [Purchase protection](../web/src/features/shopper/TrustRail.tsx) |

### Browsing and comparison

- A shopper can browse as a guest. Signing in at checkout keeps the basket by linking
  the existing session to the account.
- Select a product card or focus it and press Enter or Space to see its details. The
  compare and add-to-cart controls act independently.
- Ratings come from the merchant feed. An unrated item shows **Not yet rated**.
  A store without published products explains that it has nothing to show.
- Product cards and comparisons come from the current merchant. The assistant can
  ask for clarification when the request does not match the available range.

### Checkout and recovery

A price in a message helps filter suggestions. The spending limit is a separate control.
Changing it discards the current preview, so the shopper sees the terms again. With a
S$30 cap, the S$34 Gentle Cloud Cleanser stops before verification. No order is created.

Checkout requires a default shipping address and the test card. After the shopper
confirms the exact preview, the simulated bank asks for a six-digit code. Three incorrect
attempts lock that challenge. Return to the preview and confirm again to request a new one.

A successful checkout clears the basket and shows the receipt in the conversation.
When SMTP is off, a prepared receipt is saved to the local outbox. Delivery failure
does not undo the order.

## Merchant setup

1. **Your shop.** Open `/admin/setup`. Create a store and save its key, or use an existing
   key. Choose a brand color and optionally upload a logo. The sample store is one of
   many possible merchants.
2. **Your catalog.** Download the [Excel template](catalog-ingestion.md#the-catalog-template)
   or use a supported file. Review mappings, held rows and the proposed update on every
   page. Uploading photos for existing products applies matches immediately.
3. **Go live.** Publish the store, then open **Store setup** from the dashboard to copy
   the widget script, standalone link or QR code. Both options use the same store and
   catalog. The secret key stays out of the embed code.

After publishing, `/admin` opens the [merchant dashboard](merchant-dashboard.md).
Changes to a live listing affect future shopping requests. Past receipts retain the
product and price recorded at checkout.

## Embedded storefront

The launcher loads merchant branding and waits until the shopper opens the panel to
create the iframe. The close control, backdrop and Escape dismiss it. Escape works from
inside the storefront through an origin-checked message to the host. A narrow screen uses
the full viewport. A second copy of the script must not create another launcher.

See the [widget browser tests](../web/e2e/widget.spec.ts) and the [cross-origin setup
guide](run-sway.md#run-locally).
