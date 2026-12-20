# Sway roadmap

Sway currently supports skincare stores, an embedded widget, a standalone storefront,
a merchant dashboard and simulated checkout. The ideas below are proposals. See the
[architecture](architecture-flowchart.md) for current behavior and the
[deployment checklist](deployment-security.md) for the limits of a public demo.

## Support more product categories

The [skincare pack](../agent/packs/skincare.json) supplies language, comparison fields
and routine steps. The database, API validation, import template, cleaner, assistant
and storefront also encode skincare assumptions. A second JSON file alone would leave
those parts unchanged.

### A versioned category pack

Start by expressing the current skincare workflow in a versioned schema. Keep the
existing catalog and shopper results as a regression baseline. A registry could then
select an enabled pack by merchant and category.

| Pack data | What could use it |
| --- | --- |
| Attribute types, units, allowed values and required fields | Excel template, importer, product editor, validation and TypeScript types |
| Synonyms, exclusions and taxonomy | Cleaner, local parser and structured model output |
| Ranking strategy, constraints and comparison dimensions | Search, recommendations, product details and comparison |
| Supported claims, prompts and clarification rules | Interpreter, adviser and Guardian |
| Greeting, empty states and reporting dimensions | Storefront, setup preview and dashboard |

Keep ranking algorithms in code. A routine puts products in order, a matching strategy
ranks individual products against constraints, and a bundle groups compatible items.
A pack would select one strategy and supply its parameters.

Here is an illustrative matching strategy for a possible second category. The current
loader does not accept this schema.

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

A grind choice would also require product variants. Each variant would need its own
SKU, price and stock so the cart still refers to one unambiguous sellable item.
For a shop with several categories, keep the basket tied to the merchant and scope
preferences to the active category. Ask a clarifying question before switching when
the request is ambiguous.

### Evaluation

Before enabling a category, exercise browsing, comparison, clarification, exclusions,
unsupported claims, missing attributes and price questions. The proposed baseline is
40 conversations per category. Require every price, stock and exclusion check to pass.
Measure recommendation quality separately, with a proposed target of 90% for appropriate
clarifications and a suitable item in the top three. Keep merchant data out of fixtures
unless it has been approved for that use.

## Expand storefront customization

Today a merchant can choose a name, logo and accent color. A theme editor could add
curated starting points and allow adjustments to typography, colors, spacing, product
cards, greetings and widget appearance.

- **Preview and publish.** Store versioned drafts per merchant. Preview the greeting,
  results, comparison and checkout on desktop, mobile and embedded layouts. Expose
  only the published theme through the public profile and support rollback.
- **Validate appearance.** Use a fixed set of style properties. Check contrast for each
  text and background pair and identify the exact pair that needs adjustment. Keep
  arbitrary scripts and styles off the checkout origin.
- **Preserve shopper decisions.** Keep totals, payment status, consent wording,
  verification, declines, receipts and the simulation label under application control.
  Changing a theme or tone must leave facts and available actions intact.

## Prepare for use beyond sample data

The existing simulator and sandbox adapter are unsuitable for real purchases. A pilot
would require a separate deployment review and an agreed approach to customer data.

1. **Storage and operations.** Introduce versioned migrations, evaluate PostgreSQL and
   private object storage, move long imports to background jobs and verify backup restores.
2. **Accounts and privacy.** Add merchant key rotation, account verification, secure
   server-managed sessions, shared rate limits, retention rules and a process for deletion.
3. **Observability.** Track latency, failed imports, fallback rates and model cost by
   merchant. Redact sensitive fields and set usage limits before enabling live calls.
4. **Checkout integration.** First evaluate sending an approved cart to a merchant's
   existing checkout. Show the destination clearly, reconcile order updates and keep
   real card data out of Sway. Native payment processing would separately require
   provider-hosted card entry, authentication, capture, refunds, disputes, independent
   security testing and provider approval.

Evaluate a pilot using completed orders, repeat usage, support requests, cost per
conversation and the share of answers grounded in the merchant's catalog. Report
simulated orders separately from any verified external orders.
