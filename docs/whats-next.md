# What's next — Sway beyond the hackathon

> **Status:** draft for the team's *What's next* session · **Author:** Claude Code (Aryan's window)
> · **Written:** Sat 12 Sep 2026 (≈T+14 days; the event timeline ended 30 Aug, `docs/timeline.md`
> is absent, so there is no live deadline).
> Everything here is a **recommendation**. The team, especially Y4, decides. Decisions made in the
> session go into the `docs/HANDOFF.md` decision log.

**Vision in one line:** Sway becomes the shopping assistant any independent shop can switch on —
**for whatever it sells**, **looking like it belongs to them** — and it **takes real orders**.

That gives three tracks:

| Track | Name | The shop owner's sentence |
|---|---|---|
| **A** | Any category | "It knows *my* products, not just skincare." |
| **B** | Theme Studio | "It looks and sounds like *my* shop." |
| **C** | Real life | "Real customers bought real things through it." |

---

## 1. Where we actually are

Checked against the code on 12 Sep, not only inherited from the handoff.

- **Shipped (per HANDOFF, `4cd8242`):** self-service multi-merchant onboarding, grounded agent,
  Visa-shaped simulated checkout, tenant-scoped CRM, embeddable widget. 216 pytest / 27 Playwright
  green as recorded on 8 Sep — **not re-run for this plan.**
- **Not live anywhere:** no hosted URL, payments are simulated, SQLite, images stored as BLOBs in
  the database, in-process rate limits.
- **"A new category is a JSON file" is not true yet.** `docs/coverage.md` claims it; the code says
  otherwise:
  - `skincare` / `skin_type` / `concern` appear **~300 times across 44 files** outside `docs/`.
  - The database **refuses** any other category: `CHECK (category = 'skincare')` on merchants,
    products and sessions ([app/db.py:69](../app/db.py), `:87`, `:250`).
  - Routes reject other categories ([agent/router.py:143](../agent/router.py),
    [merchant/router.py:187](../merchant/router.py), `:606`); payments filter on it
    ([payments/service.py:363](../payments/service.py)).
  - The interpreter schema enum is `["skincare"]` and its fallback hardcodes five skin types and
    concern aliases ([agent/interpreter.py:47](../agent/interpreter.py), `:234–251`).
  - Cleaner taxonomy, catalog template, diagnostics, product validators, CRM insights and web types
    are all skincare-shaped ([merchant/catalog_cleaner.py:17](../merchant/catalog_cleaner.py),
    [merchant/catalog_template.py:19](../merchant/catalog_template.py),
    [web/src/types.ts:22](../web/src/types.ts)).
  - The pack file [agent/packs/skincare.json](../agent/packs/skincare.json) only covers greeting,
    clarification, salient dimensions, routine, comparison and guardrails, and is loaded once as a
    module constant — not per merchant ([agent/interpreter.py:17](../agent/interpreter.py)).
- **Shop customisation today:** name, one accent hex (4 presets), a logo. Widget attributes:
  position, label, accent, auto-open.
  - `persona` and `policies` are stored and editable but **no agent code reads them** — dead config.
  - Shopper CSS uses merchant variables **23 times** but has **102 raw colour literals**
    ([web/src/styles.css](../web/src/styles.css)), so most of the storefront can't be themed yet.
  - The onboarding preview hardcodes "Your skincare, personalized."
    ([MerchantAdmin.tsx:730](../web/src/features/merchant/MerchantAdmin.tsx)).

## 2. What doesn't change

These rules carry over and get stronger. Each track has to respect all five.

1. **Facts go through code; only wording goes through a model.** No model runs from the cart
   downward. (Existing.)
2. **A category changes what the agent knows, never how checkout works.** Payments stay
   category-blind. (New.)
3. **A shop changes how it looks, never what the shopper is told about price, consent or
   payment.** (New.)
4. **Only one pack's vocabulary is in the context window at a time.** (Existing, from Revision 2.)
5. **Every new table, asset and route is scoped to a merchant.** (Existing.)

---

## 3. Track A — Any category

### 3.1 What "category-trained" means for us

**Not fine-tuning.** That was assumption A2 in `docs/brief.md`, and it still holds. A fine-tuned
model per category can't be checked against the shop's catalog, goes stale whenever the catalog
changes, and takes weeks per category. A category counts as **trained** once it has four things:

1. **A pack** — the category's knowledge as versioned data.
2. **A taxonomy** — rules that turn messy merchant catalogs into the pack's attributes.
3. **A golden set** — at least 40 scripted conversations: browse, recommend, compare, clarify,
   out-of-scope, claim bait, allergy or exclusion constraints, and price questions.
4. **A passing score** — 100% on hard gates (no invented price, stock or attribute; exclusions
   respected; no regulated claims) and ≥90% on soft gates (right product in the top 3; asks a
   question when it should). *Proposed thresholds.*

A pack moves through **draft → evaluated → certified → enabled**. An uncertified pack can't be
switched on. A weak second category would make Sway look worse than skincare alone.

### 3.2 Pack v2 — one file that drives everything category-specific

| Hardcoded today in | Pack v2 section | Generated from it |
|---|---|---|
| DB `CHECK`, router validation | `id`, `version`, `status` | Pack registry; DB stores the id, the registry validates it |
| `catalog_template.py` columns | `attributes[]` — typed (enum, list, bool, number + unit, text), `required`, `facet`, `compare`, `salient`, `hard_constraint` | XLSX template, product validators, TypeScript product types |
| `catalog_cleaner.py` rules | `taxonomy` — axes → slugs → synonyms, negation | Cleaner rules + taxonomy version |
| `catalog_diagnostics.py` messages | `attributes[].required` + diagnostic copy | Upload diagnostics |
| `interpreter.py` enum + schema | derived from facet attributes | Strict tool schema (forced tool choice) |
| `interpreter.py` fallback words | `taxonomy` synonyms | Deterministic / DEMO_MODE parser |
| `recommender.py` routine + skin match | `strategy` + `match` weights | Recommender |
| `adviser.py` / interpreter prompts | `scope`, `guardrails`, `regulated_claims` | Prompt blocks |
| `guardian.py` filter allowlist | derived from attributes | Guardian checks |
| `insights.py` "concerns" | `insight_dimensions` | CRM "what shoppers asked for" |
| Landing / preview copy | `copy` — greeting, starter chips, empty states | Storefront + onboarding preview |

**Strategies are code; packs are data.** Three deterministic strategies cover most small-shop
categories. A new strategy needs engineering review; a new pack does not.

| Strategy | Shape | Fits |
|---|---|---|
| `routine` | Ordered steps, one product per step (today's behaviour) | Skincare, haircare, oral care |
| `fit` | Best match against the shopper's constraints | Coffee and tea, running shoes, pet food |
| `bundle` | A compatible set built around an anchor product | Electronics accessories, brewing gear, camera kits |

A pack for a completely different field (illustrative only, not agreed):

```json
{
  "id": "coffee-tea", "version": "1.0.0", "status": "draft", "strategy": "fit",
  "scope": "Specialty coffee beans, tea and brewing gear sold by this shop.",
  "attributes": [
    {"key": "brew_methods", "type": "enum_list", "values": ["espresso","filter","french_press","moka","cold_brew"], "facet": true, "compare": true, "salient": true},
    {"key": "roast", "type": "enum", "values": ["light","medium","dark"], "facet": true, "compare": true, "salient": true},
    {"key": "caffeine", "type": "enum", "values": ["regular","low","decaf"], "facet": true, "hard_constraint": true},
    {"key": "tasting_notes", "type": "text_list", "compare": true, "salient": true},
    {"key": "weight_g", "type": "number", "unit": "g", "compare": true}
  ],
  "taxonomy": {"brew_methods": {"filter": ["pour over","v60","drip","chemex"], "espresso": ["espresso","portafilter"]}},
  "clarify": {"recommend": ["brew_method"], "buy": ["visible_sku","quantity","grind_variant"]},
  "match": {"brew_methods": 3, "roast": 2, "caffeine": "hard"},
  "guardrails": ["No health claims about caffeine or tea.", "Decaf requests are a hard constraint."],
  "copy": {"greeting": "How do you brew at home? I'll match this roastery's beans to it.",
           "starter_chips": ["Espresso at home", "Low caffeine", "Gift for a filter fan"]},
  "insight_dimensions": ["brew_methods", "caffeine"]
}
```

Notice `grind_variant`: coffee (and shoes, and apparel) need **SKU variants**, which the product
model doesn't have. That's a platform prerequisite, not a pack detail.

### 3.3 Shops that sell more than one category

Real shops sell across categories (skin + hair + fragrance). Proposal:

- A merchant enables **many** packs; each product belongs to **one**.
- Each turn, a **category router** picks one pack. It tries a taxonomy match first and falls back
  to a model choosing from an enum of that merchant's enabled packs. Only that pack loads, so
  rule 4 still holds — per turn instead of per session.
- The cart stays **single-merchant but multi-category**. Payments are already single-merchant.
- The shopper profile gets a namespace per pack (`profile.skincare.skin_types`).
- ⚠️ **Contract change:** this replaces the "new session when the shopper switches category" rule
  in `docs/architecture-flowchart.md`, which would drop the cart. Needs Y4's OK.

### 3.4 Choosing the next categories

Score each candidate on: (a) **advice need** — does chat beat a filter? (b) **catalog richness**
— can the cleaner structure it? (c) **regulatory risk** (d) **a reachable pilot merchant**
(e) **reuses an existing strategy**.

| Candidate | Strategy | Why | Watch-outs |
|---|---|---|---|
| **Specialty coffee & tea** | `fit` / `bundle` | Genuinely different field; high advice need; many independent roasters | Needs variants (grind, weight) |
| **Haircare & body** | `routine` | Cheapest possible pack; proves shops with several categories | Close to beauty — doesn't prove "any field" alone |
| Running / sports shoes | `fit` | High ticket, heavy advice need | Needs size variants and returns handling |
| Electronics accessories | `bundle` | Very attribute-rich; compatibility is a strong use case | Compatibility facts must be in the catalog |
| Pet food & supplies | `fit` | Loyal repeat buyers | Health-adjacent claims |
| **Avoid for now** | — | Supplements, alcohol, medical devices, travel, perishables | Health-claim rules, age checks, bookings, delivery slots |

**Recommendation:** Pack #2 = **coffee & tea**, *if* we can sign a roaster as a pilot; otherwise
haircare. Let pilot access break the tie — a pack with no real merchant behind it is a demo, not
a product. Recruit that merchant during the skincare pilot (weeks 8–17).

### 3.5 Build order (strangler: change nothing visible first)

| ID | Work | Gate | Size* |
|---|---|---|---|
| A1 | Pack v2 schema, loader, registry; express skincare as `skincare@2` | All existing tests green; recommendation output on the seed catalog unchanged | 4–5 pd |
| A2 | Remove hardcoding: DB `CHECK`s (via migration), routers validate against the registry, payments stop filtering by category | Isolation and payment suites green | 4–5 pd |
| A3 | Generate template, cleaner, diagnostics, validators, TS types, interpreter and Guardian schemas from the pack | Catalog suites green; generated files match today's | 4 pd |
| A4 | Multiple packs per merchant, turn router, namespaced profile | New multi-category E2E journey | 3–4 pd |
| A5 | Pack #2 authored, golden set, certified, real pilot catalog loaded | Certification bar in §3.1 | 5 pd |
| A6 | SKU variants (`group_id` + variant attributes; cart unchanged) | Variant E2E journey | 4 pd |

\*pd = person-days, ±50%. Rough sizing for comparing options, not a promise.

---

## 4. Track B — Theme Studio

### 4.1 The boundary

**Everything above the checkout line belongs to the shop. Everything at and below it stays
unmistakably Sway's.**

**Locked components** — styled for trust. They take the shop's accent on buttons only if contrast
passes: price and total, spend-limit control, consent sheet, issuer OTP sheet, declines and
refusals, receipt, Trust Rail, the "simulated payment" label.

**Not offered, on purpose:** raw custom CSS or JavaScript, arbitrary web fonts, hiding or restyling
locked components. A stylesheet that can hide a total or re-skin the consent sheet defeats the
consent mandate. Custom JS on the checkout origin is a card-skimming risk.

White-label (remove "Powered by Sway", custom domain) is a **pricing-tier** question, not a theming
feature.

### 4.2 Three levels of control

| Level | For | Controls |
|---|---|---|
| **1 · Moods** (30 seconds) | Every shop | ~6 curated starting points that set all tokens at once. Working names: *Clinic, Botanical, Roastery, Street, Luxe, Playful*. The shop's category suggests a default. |
| **2 · Tokens** (fine-tune) | Shops with a brand guide | Colour roles (accent, ground, surface, ink, muted); type pairing from ~12 self-hosted pairings; corners (sharp / soft / round); density; button style (solid / outline / pill); image frame (square / portrait / landscape, cover / contain); light / dark / auto |
| **3 · Layout & voice** | Shops that want it to feel like theirs | Storefront layout (chat-first today / catalog-first / split); module toggles (category table, plan, ratings, compare); hero image and headline; assistant name, avatar, greeting, starter chips; **tone** preset (warm / expert / playful / minimal) — finally wiring up `persona`; widget launcher shape, label, icon, auto-open delay |

**"Describe your shop's feeling"** (stretch): the owner types one sentence and can upload a logo.

- Code extracts accent candidates from the logo's pixels.
- A model maps the sentence to a mood plus token values, using forced tool choice and a strict
  schema of enums and ranges. It never writes CSS.
- The server checks contrast, and the owner picks from three proposals.

Same rule as the rest of Sway: the model suggests, code decides.

### 4.3 How it's built

- **Storage:** `merchant_themes(theme_id, merchant_id, version, status draft|published|archived,
  schema_version, tokens_json, layout_json, content_json, created_at, published_at)`, plus
  `merchants.published_theme_id`.
- **API:** save draft, publish, roll back to a version. Public `GET /merchant/{id}/profile` gains
  the **published** theme. The widget already reads `accent_color` from there.
- **Validator:** JSON schema plus WCAG AA contrast — 4.5:1 for body text, 3:1 for large text and
  UI — on every text-on-background pair. The error names the fix: *"White button text on #E8D9B0
  is 1.4:1 — choose a darker accent or dark text."*
- **Frontend:** move every shopper-facing colour, radius and font in `styles.css` onto tokens.
  `theme.ts` goes from 2 variables to a full token map.
- **Assets:** banner and avatar go to object storage, with the same file-signature sniffing and
  size limits as the logo.
- **Editor:** controls on the left, live preview on the right.
  - Device toggle: phone / desktop / widget on a sample host page.
  - **State toggle:** greeting / results / compare / **checkout** — so owners see their theme next
    to the locked sheets before publishing.
  - Drafts autosave, Publish is explicit, and version history has one-click rollback.
  - The admin section "Brand accent" becomes "Look & feel".

| ID | Work | Size* |
|---|---|---|
| B1 | Token refactor of shopper CSS; full token map in `theme.ts`; widget applies theme | 4 pd |
| B2 | Theme schema, contrast validator, versioned storage, draft/publish/rollback API + tests | 3 pd |
| B3 | Theme Studio editor: moods, tokens, live preview with device and state toggles | 5 pd |
| B4 | Layout presets, module toggles, hero, assistant name/avatar/chips, widget launcher | 4 pd |
| B5 | Tone presets wired into wording prompts + evals proving tone never changes a fact | 2 pd |
| B6 | "Describe your feeling" assist + logo palette extraction *(stretch)* | 3 pd |

---

## 5. Track C — Real life

### 5.1 Readiness ladder — don't skip a rung

| Stage | What's real | Gate to move up |
|---|---|---|
| **0 · Public synthetic demo** | Hosted URL; fake data; simulated payments | `docs/deployment-security.md` applied; edge and external scan archived; Devpost submission confirmed; LICENSE + `v0.1-hackathon` tag |
| **1 · Design-partner pilot** | 3–5 real merchants, real catalogs, real shoppers — **no card data passes through Sway** | Two weeks live with one merchant; zero invented facts in sampled transcripts; backup restore rehearsed |
| **2 · Sway-native real payments** | Card payments through a PSP | Pentest findings closed; PSP go-live review; merchant agreement, terms and refund policy published |
| **3 · Self-serve launch** | Anyone signs up and pays | Billing, support process, status page, SLOs |

### 5.2 Stage 1 checkout: hand off, don't process

For pilots, Sway builds the **signed, server-priced cart** and the shopper consents as today.
Then Sway **hands the cart to the merchant's existing checkout**: a Shopify cart permalink, a
WooCommerce add-to-cart URL, or their PSP's payment link. Real 3DS happens there.

This means real orders with **no card data in Sway's PCI scope**. The mandate chain and Trust Rail
still record intent and cart.

Stage 2 adds a Sway-native checkout for shops without one:

- The PSP's **hosted card fields** and real 3DS replace the mock ACS and test card, so card data
  never touches our servers (aiming for the lightest PCI self-assessment).
- Add capture, refund, void, disputes and order webhooks.
- The VisaNet Connect adapter only does authorization; capture and refund need acquirer approval
  (see HANDOFF).
- Revisit Visa's agentic-commerce programmes from `docs/research/initial.md` with a Visa contact
  before building our own.

### 5.3 Platform work for Stage 1

| ID | Work | Why now | Size* |
|---|---|---|---|
| C1 | Alembic migrations + Postgres | Removing the `CHECK`s (A2) needs a migration anyway; every Track A/B table added on SQLite is one more to port later | 4 pd |
| C2 | Object storage for logos, product images, theme assets | BLOBs in the DB won't survive real catalogs | 2 pd |
| C3 | Background jobs for catalog cleaning | Real catalogs are bigger than a request timeout | 2 pd |
| C4 | Shared rate limiting; httpOnly session cookies; merchant key rotation; merchant email verification; demo login off in production | Closes the prototype trade-offs in `docs/security.md` | 3 pd |
| C5 | PDPA basics: privacy notice, shopper-data consent, retention (e.g. purge anonymous sessions), named data-protection contact, merchant data-processing terms | Real shopper emails and addresses | 2 pd + review |
| C6 | Observability: per-turn traces with pack id + version and Guardian verdicts; model cost per merchant; per-merchant spend caps | Can't run a pilot we can't see | 3 pd |
| C7 | Cart handoff to Shopify / WooCommerce / payment link | Stage 1 checkout | 3 pd |
| C8 | Catalog import from Shopify / WooCommerce | Pilot merchants already have catalogs there; CSV is friction | 4 pd |
| C9 | Backups + restore rehearsal | Stage 1 gate | 1 pd |

### 5.4 Pilot metrics — agree before the first merchant goes live

- **Assisted conversion:** chat sessions that reach an order or handoff, compared with the shop's
  own baseline.
- **Assisted revenue share and AOV** vs unassisted.
- **Sign-up to live agent** with a real, messy catalog — target under 30 minutes.
- **Grounding:** zero invented facts in a weekly sample of 50 transcripts.
- **Cost per conversation** vs revenue per conversation.
- **Would they pay?** Ask each merchant four weeks into their pilot.

---

## 6. Suggested order

**Assumes** four people part-time at about 8 h/week each (≈4 person-days/week, ≈20 pd per
five-week phase). Recalibrate at the end of every phase.

**Real life first, on skincare.** A pilot doesn't need a second category: today's product can
serve skincare merchants once the Stage 1 platform work is done. Running that pilot while Tracks A
and B are built pays three ways:

- Real transcripts feed the golden sets.
- Real merchants tell us what they actually want to customise.
- A1's "nothing visible changes" gate doubles as protection for a live pilot.

| Weeks | Phase | Track A | Track B | Track C | Load* |
|---|---|---|---|---|---|
| 1–2 | **0 · Real enough to show** | Pack v2 RFC | Theme RFC + locked-component list | Stage 0 demo · decisions D1–D8 · pilot outreach · C1 starts | 8 / 8 pd |
| 3–7 | **1 · Pilot-ready platform** | — | B1 (tokens + moods in today's admin) | C1 done, C2, C3, C4, C5, C6, C7, C9 | 20.5 / 20 pd |
| 8–12 | **2 · Wave 1 pilot: skincare** | A1, A2, A3 | B2 | 2–3 skincare merchants live; weekly transcript review | 21 / 20 pd |
| 13–17 | **3 · Second field + Studio** | A4, A5 | B3, B5 | Wave 1 continues; recruit the pack #2 merchant | 20.5 / 20 pd |
| 18+ | **4 · Widen** | Wave 2 pilot on pack #2; A6; pack #3 | B4, B6 | C8; Stage 2 decision based on pilot metrics | — |

\*Load = sized work vs assumed capacity, counting pilot support at 1 pd/week. Estimates are ±50%,
so treat every phase as full.

**Two critical paths:**

- **Real life:** Stage 0 → C1 → C2–C7, C9 → wave 1 (week 8).
- **Any category:** C1 → A1 → A2 → A3 → A4 → A5 → wave 2 (≈ week 18).

**Already deferred past week 17:** B4, B6, A6, C8. **Next cuts if we slip:** B5, then B3. Moods and
tokens from B1/B2 still ship without the full editor.

---

## 7. Decisions for the session

| # | Decision | Recommendation |
|---|---|---|
| D1 | Which category is pack #2? | Coffee & tea if a roaster pilot is reachable; otherwise haircare |
| D2 | Shops with several categories: route a pack per turn? | Yes. Replaces the flowchart's "new session per category" rule — **contract change, Y4** |
| D3 | Pilot checkout | Cart handoff to the merchant's existing checkout; Sway-native payments wait for Stage 2 |
| D4 | Hosting, Postgres, object storage; who owns the edge scan | Pick one provider covering all three; name the owner today |
| D5 | Customisation ceiling | Moods + tokens + layouts; no raw CSS/JS; locked trust components |
| D6 | Pilot terms | Free for a fixed period; written consent before any transcript is used in a golden set |
| D7 | Licence and repo visibility | Decide before the first real catalog arrives. The repo is **public**: real merchant catalogs, transcripts and pilot contacts must never be committed |
| D8 | Track owners | One owner per track; claimed in the session |

## 8. Session agenda (90 min)

| Min | Block | Output |
|---|---|---|
| 10 | Where we are (§1); confirm the Devpost submission | Shared picture of the current state |
| 15 | Vision + the five rules (§2) | Agreed or edited |
| 25 | D1–D5 | Decisions recorded |
| 15 | D6–D8 | Owners named |
| 15 | Claim Phase 0 tasks; set the next check-in | Claimed tasks with dates |
| 10 | Risks (§9) | Anything to cut |

After the session: run `HANDOFF` so the decisions land in the decision log. Also decide whether
`docs/tasks.md` comes back — it was deleted on 29 Aug and this plan doesn't recreate it without
the team's say-so.

## 9. Risks

- **Three tracks at once for a part-time team.** Mitigation: every phase is loaded to capacity
  with named cuts; real life comes first on the product we already have; the Studio editor waits
  until tokens and the theme API exist.
- **Breadth hurts depth.** A shallow second pack undermines the skincare story. Mitigation: the
  certification gate.
- **Catalog text is untrusted model input.** New categories mean new merchants' descriptions,
  which could carry prompt injection. Mitigation: Guardian stays authoritative; injection cases go
  into every golden set.
- **Theme misuse.** Unreadable contrast, or a shop dressing up as a bank or as Visa. Mitigation:
  validator, locked components, merchant terms.
- **Regulated claims differ by category and country.** Mitigation: a `regulated_claims` section in
  each pack, backed by a `RESEARCH` memo on Singapore rules (cosmetics, supplements, pet health)
  before that pack is certified.
- **Model cost grows with real traffic.** Mitigation: per-merchant caps (C6) and cost per
  conversation tracked from day one.

## 10. Not doing in this phase

- Fine-tuned models per category
- Cross-merchant marketplace or concierge (Direction B stays rejected: split baskets and
  settlement)
- Voice-first
- Raw CSS/JS customisation
- Storing card numbers or becoming a payment processor
- Native mobile apps
- Theming the merchant admin — Track B is the shopper-facing storefront and widget
