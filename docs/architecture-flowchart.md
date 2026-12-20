# Sway architecture

A merchant publishes one skincare catalog. The hosted storefront and the embedded widget
both open the same React shopping experience. FastAPI serves the store, answers chat
requests and handles simulated checkout. The assistant can suggest a product, but only
the checkout service can price a cart and create an order.

[Run Sway](run-sway.md) · [API contracts](contracts.md) · [User journeys](ux.md) · [Tests](testing.md)

## Runtime

```mermaid
flowchart TD
    Site[Merchant website] --> Widget[widget.js]
    Widget -->|Storefront iframe| Shop[React storefront]
    Link[Store link or QR code] --> Shop
    Admin[Setup and dashboard] -->|Merchant key| Merchant[Merchant and catalog routes]
    Shop -->|Shopper account| Consumer[Consumer routes]
    Shop -->|Session token| Agent[Shopping agent]
    Agent -->|Read products| Merchant
    Agent -.->|Optional language tasks| Model[OpenAI]
    Agent -->|Cart, consent, payment| Pay[Payment service]
    Shop -->|Simulated verification| Bank[Issuer routes]
    Bank --> IssuerDB[(issuer.db)]
    Pay --> IssuerDB
    Pay --> Simulator[Simulator or Visa sandbox]
    Merchant --> DB[(sway.db)]
    Consumer --> DB
    Agent --> DB
    Pay --> DB
```

The routers share one [FastAPI process](../app/main.py). Calls between Python modules run
in process. The web client uses `/api`, which the [Vite proxy](../web/vite.config.ts) or
[deployment rewrite](../web/vercel.json) strips before forwarding the request.

| Component | Where to look |
| --- | --- |
| App startup, settings, request guards and SQLite schema | [app](../app/) |
| Store setup, catalog ingestion, accounts and dashboard | [merchant](../merchant/) |
| Conversation routing, product selection and response validation | [agent](../agent/) |
| Pricing, signed approvals, simulated issuer and authorization | [payments](../payments/) |
| Page routing and browser credentials | [App.tsx](../web/src/App.tsx), [api.ts](../web/src/api.ts) |
| Cross-origin launcher and sample host | [widget.js](../web/public/widget.js), [demo site](../demo-site/index.html) |
| Sample store and transaction history | [seed](../seed/) |

## Publishing a store

1. **Register.** The setup page creates a merchant and shows its API key once. Subsequent
   admin requests use that key. The merchant ID is public and appears in both storefront URLs.
2. **Stage.** The [catalog pipeline](../merchant/catalog_pipeline.py) reads CSV, XLSX or JSON,
   maps headers, validates fields and builds a preview. Model-assisted classification and
   diagnostic wording are optional. Product identifiers, prices and stock come from the input.
3. **Review.** Each publication plan binds an approval token to the staged rows, catalog state
   and update mode. The setup screen requires every page to be reviewed. A changed catalog
   requires fresh review.
4. **Publish.** Setup approves the selected plan and updates the merchant configuration to
   `published`. A draft store's catalog stays private. Storefront links and scripts come from
   `WEB_BASE_URL`. An image ZIP updates existing live products separately from a staged import.
5. **Manage.** The [dashboard](merchant-dashboard.md) reads the merchant's orders, sessions and
   products on demand. A summary can be reworded by a model. The server discards a rewrite
   that introduces a new number.

See the [import contract](catalog-ingestion.md) for field definitions, limits and update modes.

## Shopping and recommendations

A session belongs to one merchant. It starts with an optional spending limit and either
an authenticated consumer or a guest identity. Signing in can attach the existing session
to the shopper so the browser keeps the current basket.

```mermaid
flowchart LR
    Turn[Shopper message] --> Router[Turn router]
    Router -->|Greeting or empty store| Reply[Local reply]
    Router --> Interpret[Interpret request]
    Interpret --> Guard[Validate scope and filters]
    Guard -->|Missing or unsupported| Clarify[Clarify or explain boundary]
    Guard --> Catalog[Merchant catalog]
    Catalog --> Facts[Cards, categories or comparison]
    Catalog --> Advice[Answer or routine]
    Advice --> Check[Check product references and claims]
    Check --> Reply
```

- [The router](../agent/router.py) resolves the merchant, loads context and returns typed
  events. The browser calls `/agent/turn` for JSON. `/agent/message` serializes the same
  completed turn as server-sent events.
- [The interpreter](../agent/interpreter.py) runs locally by default. With live language
  features enabled it can request structured output and fall back to local parsing.
- [The skincare pack](../agent/packs/skincare.json) defines routine steps and comparison
  fields. Schema validation, ingestion and UI types also assume skincare. Supporting
  another category would require changes beyond adding a pack.
- [The recommender](../agent/recommender.py) builds routines from product attributes.
  [The adviser](../agent/adviser.py) handles questions. [Guardian](../agent/guardian.py)
  checks merchant scope, selected products and generated text. Comparisons read up to
  three products directly from the catalog.

[View the detailed agent diagram](agent-architecture.png).

## Checkout

The basket in the browser is editable. A server-issued preview defines the purchase the
shopper can approve. No language model runs during pricing, consent, verification or payment.

```mermaid
sequenceDiagram
    participant S as Storefront
    participant A as Agent routes
    participant P as Payment service
    participant B as Simulated issuer
    S->>A: Select SKUs and quantities
    A->>P: Build cart from stored product rows
    alt Above spending limit
        P-->>S: Decline before issuer contact
    else Within limit or no limit
        P-->>S: Cart preview, address and exact total
        S->>A: Confirm cart_id
        A->>P: Record consent and issue payment token
        P-->>S: Payment mandate and cart details
        S->>B: Request challenge for confirmed cart
        S->>B: Submit verification code
        B-->>S: Single-use bank token on approval
        S->>A: Pay with tokens and idempotency key
        A->>P: Verify signed request and authorize
        P-->>S: Receipt on approval or reason for decline
    end
```

### What the shopper approves

| Record | What it binds | Lifetime |
| --- | --- | --- |
| Intent | Merchant, category, currency and optional spending limit | 3 hours |
| Cart | Intent, items, quantities, server prices, total and shipping address fingerprint | 10 minutes |
| Payment | Cart hash, payment token and confirmation | 5 minutes |

The shopping session itself lasts 12 hours. A price mentioned in chat is a search
preference. Changing or clearing the limit through the dedicated control creates a new
intent version and invalidates open previews and pending confirmations. A spending limit
alone never authorizes a purchase.

[The payment service](../payments/service.py) checks stock, the active intent, default
address and test card when it builds the preview. The issuer re-reads the confirmed cart
before opening a challenge. Three incorrect codes lock that challenge. Successful verification
returns a five-minute token bound to the session and transaction.

The payment route signs and verifies the request locally using [Ed25519](../payments/tap.py).
The service checks the payment mandate, payment token and issuer token before invoking
the configured adapter. Retrying a completed payment with the same idempotency key and
cart returns the recorded result. A new transaction needs a new key.

## Storage and deployment

| Default location | Contents |
| --- | --- |
| `var/sway.db` | Merchants, catalog revisions, images, consumer accounts, shopping sessions, mandates, carts, transactions, orders and trust events |
| `var/issuer.db` | Simulated challenges and issuer tokens |
| `var/agent-ed25519.pem` | Local signing key |
| `var/merchant-key.txt` | Sample store key written by the seed command |
| `var/outbox/` | Rendered receipt emails when SMTP is disabled |

Keep these files private. The issuer and storefront use separate database transactions.
Authorization runs outside the database lock. An adapter error or declined authorization
releases the reserved issuer token. Receipt delivery runs after order creation.

The default simulator never charges a card. The optional VisaNet Connect sandbox adapter
supports authorization only. Read the [payment design references](research/initial.md),
[access model](security.md) and [hosting checklist](deployment-security.md) before
deploying a synthetic demo.
