# Sway API contracts

Paths below are relative to the FastAPI root. In the browser, add the `/api` prefix.
For example, the same health check is available at `http://127.0.0.1:8000/health` and
`http://127.0.0.1:5173/api/health` in [local development](run-sway.md#run-locally).

Use JSON for request bodies unless a route takes a file. Money fields ending in `_cents`
are integers. The sample store and spending limits use SGD. Treat IDs and tokens as opaque.
To explore request schemas, start the local API with `API_DOCS_ENABLED=1` and open
[Swagger UI](http://127.0.0.1:8000/docs). Production mode disables these docs.

## Service status

- `GET /` returns the API name and paths for the health check and local documentation.
- `GET /health` reports `status`, `category`, `ai_mode`, `payment_mode` and `payment_ready`.
  The readiness flag checks local adapter configuration without sending a transaction.

## Credentials

| Scope | Header | Obtained from |
| --- | --- | --- |
| One store | `X-Merchant-Key` | `api_key` from `POST /merchant/onboard`, shown once |
| Shopper account | `Authorization: Bearer <token>` | `token` from registration or login |
| Shopping session | `X-Session-Token` | `session_token` from `POST /agent/session`, shown once |

A public merchant ID belongs in a storefront link or widget tag. Keep the merchant key
private. The browser holds the session token in memory and the other two credentials in
per-tab storage. See [tenant isolation](security.md) for expiry and access checks.

## Store setup

[Merchant and catalog handlers](../merchant/router.py) serve the following routes.

| Route | Access and behavior |
| --- | --- |
| `POST /merchant/onboard` | Public. Send `name`, optionally `size` (`sme` or `enterprise`), `category` (`skincare`) and `currency` (default `SGD`). Returns `merchant_id`, `api_key`, `embed_snippet` and `hosted_url`. |
| `GET /merchant/me` | Resolves the private store configuration from the merchant key. |
| `GET /merchant/demo-store` | Public, normally returns `available: false`. Local one-click access requires `DEMO_LOGIN_ENABLED=1` and a valid seeded key file. |
| `GET /merchant/{merchant_id}/profile` | Public name, color, logo URL and status for the widget. |
| `GET /merchant/{merchant_id}/logo` | Public brand image. |

The following paths start with `/merchant/{merchant_id}` and require the matching merchant key.

| Method and suffix | Behavior |
| --- | --- |
| `GET /config`, `PUT /config` | Read or update the name, size, currency, accent color, persona, policies or store status (`draft` or `published`). |
| `POST /logo`, `DELETE /logo` | Upload a brand image as multipart field `file` or remove it. |
| `GET /snippet` | Returns `snippet` and `hosted_url` using the configured public web address. |
| `POST /catalog/uploads` | Stage a multipart `file` with optional `sheet_name`, or send a JSON catalog. `POST /catalog` is an alias. |
| `GET /catalog/uploads/{upload_id}` | Page through the preview with `offset` and `limit`. Includes diagnostics and publication plans. |
| `POST /catalog/uploads/{upload_id}/approve` | Send `mode` (`replace` or `upsert`), the matching `approval_token` and `reviewed_row_count`. |
| `POST /catalog/images` | Upload a ZIP of photos for existing products. Matches apply immediately. |
| `GET /products`, `POST /products` | List private inventory, including sold-out items, or add a product (201). |
| `PUT /products/{sku}` | Edit listing fields while keeping the SKU fixed. |
| `GET /insights` | Dashboard for `days` (1–45, default 30). |
| `POST /insights/summary` | Accepts `question`, `scope` and `days` to summarize a report. |

Catalog approval updates product rows. Publishing the store also requires setting its
configuration status to `published`. See [catalog ingestion](catalog-ingestion.md) and
[dashboard reports](merchant-dashboard.md).

## Catalog reads

- `GET /catalog/template` downloads the blank XLSX template and examples.
- `GET /catalog/search?merchant_id=m_mysa` accepts `q`, `category`, `max_price_cents`,
  JSON-encoded `attrs` and `limit`. The response includes `results`.
- `GET /catalog/product/{sku}?merchant_id=m_mysa` returns a product within that store.
- `GET /catalog/images/{image_id}` returns image bytes.

Search and detail reads expose published products. A merchant key allows its own draft
inventory to be read. A stored image becomes public when attached to a live product in a
published store.

## Shopper accounts

`POST /consumer/register` accepts `email`, `password` and optional `display_name`.
`POST /consumer/login` accepts `email` and `password`. Pass the resulting bearer token on
the remaining account routes.

| Route | Behavior |
| --- | --- |
| `GET /consumer/me` | Resolve the signed-in shopper. |
| `POST /consumer/logout` | Revoke the presented token. |
| `GET /consumer/{consumer_id}/addresses` | List the shopper's addresses. |
| `POST /consumer/{consumer_id}/addresses` | Add `recipient`, `lines` (1–4), `postal_code` and optional two-letter `country` (default `SG`). |
| `PUT /consumer/{consumer_id}/addresses/{address_id}/default` | Choose the address used for subsequent cart previews. |

## Conversation

Start with `POST /agent/session`. A minimal request for the seeded store is
`{"merchant_id":"m_mysa"}`. Optional fields are `category` and a positive `budget_cents`.
A bearer token starts a signed-in session. Otherwise the session is anonymous.

Keep the returned `session_id` and `session_token`. The response also includes the merchant
branding, `consumer_id`, `anonymous`, `intent_mandate_id`, `category_pack_id`, `greeting`,
`budget_cents` and `payment_mode`. Send the session header on every subsequent agent call.

| Route | Request and result |
| --- | --- |
| `GET /agent/session/{session_id}` | Read current session state. |
| `PUT /agent/session/{session_id}/identity` | Also send the consumer token to claim a guest visit without losing its basket. |
| `PUT /agent/session/{session_id}/limit` | Send `{"budget_cents":5000}` for S$50 or `{"budget_cents":null}` to clear. Invalidates pending carts and creates a new intent. |
| `PUT /agent/session/{session_id}/card` | Send test values for `number`, `expiry_month`, `expiry_year`, `cvc` and `holder`. Only brand, last four, expiry and holder are stored. |
| `PUT /agent/session/{session_id}/receipt-email` | Set `email` or send `null` to clear the session override. |
| `POST /agent/turn` | Send `session_id` and `text` (up to 2,000 characters). Returns an `events` array. |
| `POST /agent/message` | Same input, returned as a finite server-sent event stream ending in `done`. |
| `POST /agent/action` | Send `session_id`, `action` and the action-specific fields below. Returns one `{type, data}` object. |

[Turn handlers](../agent/router.py) emit `token` (reply text), `clarification`,
`safety_boundary`, `category_table`, `product_cards`, `routine` and `comparison`.
A turn can contain several events. Read the payload from each event's `data` field.

In a `routine` event, `steps[].order` starts at 1 and increases by 1 for each recommended
step in application order. Steps without a match appear separately in `missing_steps`.
For example, if only Cleanse and Moisturise match, their numbers are 1 and 2.

| Action | Additional fields | Result type |
| --- | --- | --- |
| `search` | `text` | `events` |
| `browse_category` | `routine_step` from the [skincare pack](../agent/packs/skincare.json) | `product_cards` |
| `compare` | `skus` with at least two distinct products, up to three shown | `comparison` |
| `select` | `items` with `sku` and `quantity` (1–10 per entry), or a single `sku` and optional `quantity` | `cart` |

## Simulated checkout

Use only synthetic addresses and the prefilled test card. The following calls all require
`X-Session-Token`. The [storefront](../web/src/features/shopper/ShopperApp.tsx) shows how
to pass each result to the next call.

1. **Preview.** Send `select` to `POST /agent/action`. Check `data.status` before continuing.
   A preview contains `cart_id`, `cart_mandate_id`, `cart_hash`, items, total, currency,
   merchant, address, masked card details and expiry. Show the preview to the shopper.
2. **Confirm.** After approval, send the preview's **`cart_id`** to `POST /agent/confirm`.
   The separate `cart_mandate_id` identifies a record in the consent chain.

   ```json
   {
     "session_id": "ses_example",
     "cart_id": "cart_example",
     "confirmation": {"method": "click"}
   }
   ```

   The other supported method is `button`. An optional `receipt_email` can accompany
   confirmation. Keep the response's `payment_mandate_id` and `token_id`.
3. **Request verification.** Send `session_id`, `consumer_id` and the confirmed
   `merchant_id`, `cart_hash`, `amount_cents` and `currency` to `POST /bank/challenge`.
   The issuer checks them against the stored purchase and returns `challenge_id`.
4. **Verify.** Send `session_id`, `challenge_id` and `code` to `POST /bank/verify`.
   The demo code is `492118`. Approval yields a single-use `bank_token`. Three incorrect
   codes lock the challenge. Return to the preview to start again.
5. **Pay.** Send `session_id`, `cart_id`, `payment_mandate_id`, `token_id` and `bank_token`
   to `POST /agent/pay`. Supply a unique `Idempotency-Key` header and reuse it for retries
   of the same purchase. An approved result includes a receipt.

The agent signs and verifies the authorization request in process. The lower-level
`POST /pay/authorize` endpoint requires an `Idempotency-Key` and a signed request with
`Content-Digest`, `Signature-Input` and `Signature`. The browser uses `/agent/pay`.

## Receipts and trust events

[Payment and issuer routes](../payments/router.py) check the originating session token
before returning any of these records.

| Route | Returns |
| --- | --- |
| `GET /bank/token/{bank_token}?session_id=…` | Issuer token status and binding details |
| `GET /pay/mandates/{mandate_id}/chain` | Linked signed records |
| `GET /pay/receipt/{transaction_id}` | Receipt stored with the order |
| `GET /trust/events/snapshot?session_id=…` | JSON `events` array |
| `GET /trust/events?session_id=…` | Stored `trust_event` entries followed by `done` |

## Errors and declines

Application exceptions use `detail.error` with `code`, `message` and `details`.
FastAPI request validation can instead return a 422 with a list in `detail`.
Always inspect the response body, since an HTTP 200 can carry a declined cart,
verification or payment.

| Signal | How to recover |
| --- | --- |
| `ADDRESS_REQUIRED` or `CARD_REQUIRED` | Supply the missing test details and request a new preview. |
| `AMOUNT_EXCEEDS_MANDATE` | Reduce the basket or let the shopper change the limit. The issuer has not been contacted at preview time. |
| `OUT_OF_STOCK` | Refresh the product and revise the quantity. |
| `MANDATE_EXPIRED` or `CART_HASH_MISMATCH` | Refresh the session or cart and collect fresh approval. |
| `BANK_AUTH_DECLINED` | Check remaining attempts. A locked challenge returns 429 and requires a fresh challenge. |
| `IDEMPOTENCY_MISMATCH` | Check which purchase the key belongs to before retrying. |

[Checkout sequence](architecture-flowchart.md#checkout) · [Executable examples](../tests/test_api_flow.py)
