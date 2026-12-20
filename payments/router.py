from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, Header, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.auth import assert_session
from app.db import connect, issuer_connect, json_load
from app.errors import api_error
from payments.service import (
    authorize_payment,
    create_bank_challenge,
    mandate_chain,
    record_trust,
    verify_bank_challenge,
)
from payments.tap import verify_tap_request

bank_router = APIRouter(prefix="/bank", tags=["issuer"])
pay_router = APIRouter(prefix="/pay", tags=["payments"])
trust_router = APIRouter(prefix="/trust", tags=["trust"])


class BankChallengeRequest(BaseModel):
    consumer_id: str = Field(min_length=1, max_length=64)
    cart_hash: str = Field(min_length=1, max_length=128)
    amount_cents: int = Field(gt=0)
    currency: str = Field(default="SGD", min_length=3, max_length=3)
    merchant_id: str = Field(min_length=1, max_length=64)
    session_id: str = Field(min_length=1, max_length=64)


class BankVerifyRequest(BaseModel):
    challenge_id: str = Field(min_length=1, max_length=64)
    code: str = Field(min_length=1, max_length=20)
    session_id: str = Field(min_length=1, max_length=64)


def _challenge_cart(session_id: str, cart_hash: str, *, must_be_consented: bool = False):
    query = (
        "SELECT c.*,s.consumer_id FROM carts c JOIN sessions s ON s.session_id=c.session_id "
        "WHERE c.session_id=? AND c.cart_hash=? AND c.status='consented'"
        if must_be_consented
        else "SELECT c.*,s.consumer_id FROM carts c JOIN sessions s ON s.session_id=c.session_id "
        "WHERE c.session_id=? AND c.cart_hash=?"
    )
    with connect() as connection:
        return connection.execute(query, (session_id, cart_hash)).fetchone()


@bank_router.post("/challenge")
def bank_challenge(
    body: BankChallengeRequest,
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
) -> dict[str, Any]:
    assert_session(body.session_id, x_session_token)
    cart = _challenge_cart(body.session_id, body.cart_hash, must_be_consented=True)
    if not cart or any(
        (
            cart["consumer_id"] != body.consumer_id,
            cart["total_cents"] != body.amount_cents,
            cart["currency"] != body.currency,
            cart["merchant_id"] != body.merchant_id,
        )
    ):
        raise api_error(
            409,
            "BANK_CONTEXT_MISMATCH",
            "The bank challenge does not match this session's confirmed cart.",
        )
    response = create_bank_challenge(
        session_id=body.session_id,
        consumer_id=cart["consumer_id"],
        cart_hash=cart["cart_hash"],
        amount_cents=cart["total_cents"],
        currency=cart["currency"],
        merchant_id=cart["merchant_id"],
    )
    record_trust(
        body.session_id,
        "issuer",
        "Bank verification requested",
        detail={"challenge_id": response["challenge_id"]},
    )
    return response


@bank_router.post("/verify")
def bank_verify(
    body: BankVerifyRequest,
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
) -> dict[str, Any]:
    assert_session(body.session_id, x_session_token)
    with issuer_connect() as connection:
        challenge = connection.execute(
            "SELECT session_id,cart_hash FROM challenges WHERE challenge_id=?", (body.challenge_id,)
        ).fetchone()
    if not challenge:
        raise api_error(404, "BANK_AUTH_DECLINED", "The bank challenge was not found.")
    if challenge["session_id"] != body.session_id or not _challenge_cart(
        body.session_id, challenge["cart_hash"], must_be_consented=True
    ):
        raise api_error(
            403,
            "BANK_CHALLENGE_FORBIDDEN",
            "That bank challenge does not belong to this shopping session.",
        )
    response = verify_bank_challenge(body.challenge_id, body.code)
    # Report a locked challenge only after the issuer transaction commits the last attempt.
    if response.get("attempts_remaining") == 0:
        raise api_error(
            429, "BANK_AUTH_DECLINED",
            "Too many incorrect codes. Return to the preview to start a new verification.",
        )
    if response["status"] == "approved":
        record_trust(
            body.session_id,
            "issuer",
            "Bank verified this transaction",
            detail={"issuer": response["issuer"], "eci": response["eci"]},
        )
    return response


@bank_router.get("/token/{bank_token}")
def bank_token_status(
    bank_token: str,
    session_id: str,
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
) -> dict[str, Any]:
    assert_session(session_id, x_session_token)
    with issuer_connect() as connection:
        row = connection.execute(
            "SELECT bank_token,session_id,issuer,eci,cart_hash,status,expires_at FROM issuer_tokens "
            "WHERE bank_token=?",
            (bank_token,),
        ).fetchone()
    if not row:
        raise api_error(404, "BANK_TOKEN_MISSING", "The bank token was not found.")
    if row["session_id"] != session_id or not _challenge_cart(session_id, row["cart_hash"]):
        raise api_error(403, "BANK_TOKEN_FORBIDDEN", "That bank token is not yours.")
    return {key: row[key] for key in ("bank_token", "issuer", "eci", "status", "expires_at")}


@pay_router.post("/authorize")
async def authorize(
    request: Request,
    idempotency_key: str = Header(alias="Idempotency-Key"),
) -> dict[str, Any]:
    raw_body = await request.body()
    authority = request.headers.get("host", "localhost:8000")
    verification = verify_tap_request(
        method=request.method,
        authority=authority,
        path=request.url.path,
        body=raw_body,
        headers=dict(request.headers),
        expected_tag="agent-payer-auth",
    )
    payload = json.loads(raw_body)
    record_trust(
        payload["session_id"],
        "signature",
        "Trusted agent payer request verified",
        detail={"keyid": verification["keyid"], "tag": verification["tag"]},
    )
    return authorize_payment(payload, idempotency_key)


@pay_router.get("/mandates/{mandate_id}/chain")
def chain(
    mandate_id: str,
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
) -> dict[str, Any]:
    with connect() as connection:
        owner = connection.execute(
            "SELECT session_id FROM mandates WHERE mandate_id=?", (mandate_id,)
        ).fetchone()
    if not owner:
        raise api_error(404, "NO_MANDATE", "The mandate was not found.")
    # The chain is this shopper's consent trail; it is read with the session that made it.
    assert_session(owner["session_id"], x_session_token)
    result = mandate_chain(mandate_id)
    if not result["links"]:
        raise api_error(404, "NO_MANDATE", "The mandate was not found.")
    return result


@pay_router.get("/receipt/{transaction_id}")
def receipt(
    transaction_id: str,
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
) -> dict[str, Any]:
    with connect() as connection:
        order = connection.execute(
            "SELECT session_id, evidence_json FROM orders WHERE transaction_id=?",
            (transaction_id,),
        ).fetchone()
    if not order:
        raise api_error(404, "NO_TRANSACTION", "The receipt was not found.")
    # A receipt carries the shopper's items, totals and address: it belongs to the session
    # that bought it, not to whoever can name a transaction id.
    assert_session(order["session_id"], x_session_token)
    return json_load(order["evidence_json"], {})["receipt"]


def _trust_rows(session_id: str) -> list[dict[str, Any]]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM trust_events WHERE session_id=? ORDER BY seq", (session_id,)
        ).fetchall()
    return [
        {
            **dict(row),
            "detail": json_load(row["detail_json"], {}),
        }
        for row in rows
    ]


@trust_router.get("/events/snapshot")
def trust_snapshot(
    session_id: str,
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
) -> dict[str, Any]:
    assert_session(session_id, x_session_token)
    return {"events": _trust_rows(session_id)}


@trust_router.get("/events")
def trust_events(
    session_id: str,
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
) -> StreamingResponse:
    assert_session(session_id, x_session_token)

    def stream():
        for event in _trust_rows(session_id):
            yield f"event: trust_event\ndata: {json.dumps(event)}\n\n"
        yield "event: done\ndata: {}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")

