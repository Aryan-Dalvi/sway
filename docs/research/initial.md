# Payment design references

Sway keeps two questions separate. Which agent made the request? What did the shopper
approve? The local simulator uses signed requests for the first question and signed
purchase records for the second.

## Request identity

[Visa Trusted Agent Protocol specification](https://developer.visa.com/capabilities/trusted-agent-protocol/trusted-agent-protocol-specifications/)
and the [reference implementation](https://github.com/visa/trusted-agent-protocol) provide
background for the request format in [payments/tap.py](../../payments/tap.py). Sway signs
the request with its own key and checks the signature, timestamp, tag and nonce locally.
The application does not participate in a live agent registry.

## Shopper consent

Sway links three records inspired by the Agent Payments Protocol (AP2). An intent records
the merchant and optional spending limit. A cart records the products, total and shipping
address fingerprint. A payment mandate records confirmation for that cart and its payment
token. [Payment service](../../payments/service.py) builds these records and enforces
their relationships. Changing a limit invalidates open previews and requires fresh consent.

## Payment integration

The [Visa Intelligent Commerce overview](https://developer.visa.com/capabilities/visa-intelligent-commerce/overview)
and [reference agent](https://github.com/visa/vic-reference-agent) are background reading.
Sway simulates issuer verification locally. Its optional [VisaNet Connect adapter](../../payments/visa_client.py)
targets sandbox authorization only. These design references imply no certification or
production payment capability.

See [how checkout runs](../architecture-flowchart.md#checkout) and the
[deployment boundaries](../deployment-security.md).
