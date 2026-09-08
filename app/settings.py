from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def _load_env_file(path: Path = ROOT / ".env") -> None:
    """Load .env into os.environ. Real environment variables always win.

    Settings below is a dataclass, so its field defaults are read once when the class
    body executes on import — this has to run before that, not lazily.
    """
    if not path.exists():
        return
    try:
        from dotenv import load_dotenv
    except ImportError:  # keep the app runnable on a venv without python-dotenv
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip().removeprefix("export ").strip()
            os.environ.setdefault(key, value.strip().strip("\"'"))
    else:
        load_dotenv(path, override=False)


_load_env_file()


def _csv_env(name: str, default: str) -> tuple[str, ...]:
    return tuple(value.strip() for value in os.getenv(name, default).split(",") if value.strip())


@dataclass(frozen=True)
class Settings:
    deployment_env: str = os.getenv("DEPLOYMENT_ENV", "local").strip().lower()
    database_path: Path = Path(os.getenv("DATABASE_PATH", ROOT / "var" / "sway.db"))
    issuer_database_path: Path = Path(
        os.getenv("ISSUER_DATABASE_PATH", ROOT / "var" / "issuer.db")
    )
    signing_key_path: Path = Path(
        os.getenv("AGENT_PRIVATE_KEY_PATH", ROOT / "var" / "agent-ed25519.pem")
    )
    agent_kid: str = os.getenv("AGENT_KID", "sway-demo-agent-1")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5-mini")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    demo_mode: bool = os.getenv("DEMO_MODE", "1") != "0"
    signature_enforce: bool = os.getenv("SIGNATURE_ENFORCE", "enforce") == "enforce"
    api_base_url: str = os.getenv("API_BASE_URL", "http://localhost:8000")
    api_docs_enabled: bool = os.getenv("API_DOCS_ENABLED", "0") == "1"
    auto_seed_demo: bool = os.getenv("AUTO_SEED_DEMO", "0") == "1"
    https_only: bool = os.getenv("HTTPS_ONLY", "0") == "1"
    allowed_hosts: tuple[str, ...] = _csv_env(
        "ALLOWED_HOSTS", "localhost,127.0.0.1,testserver"
    )
    cors_origins: tuple[str, ...] = _csv_env(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    )
    max_request_body_bytes: int = int(os.getenv("MAX_REQUEST_BODY_BYTES", str(30 * 1024 * 1024)))
    # Prefix the storefront resolves catalog image URLs against. The default matches the
    # web app's own API base, so an <img> served from the site reaches the API through the
    # same proxy every other call already uses.
    catalog_image_base_url: str = os.getenv("CATALOG_IMAGE_BASE_URL", "/api")
    web_base_url: str = os.getenv("WEB_BASE_URL", "http://localhost:5173")
    merchant_hard_ceiling_cents: int = int(os.getenv("MERCHANT_HARD_CEILING_CENTS", "50000"))

    # One-click demo sign-in for the seeded store. When on, GET /merchant/demo-store hands
    # out the seeded merchant's API key to anyone who asks, so that a judge (or a teammate,
    # or a phone) can open the admin page without finding a key first.
    #
    # That is a deliberate trade, and it is only ever the seeded demo store: the key is read
    # from var/merchant-key.txt, which exists only where `python -m seed.reset` has run. Set
    # DEMO_LOGIN_ENABLED=0 for any deployment where the demo store holds anything real.
    demo_login_enabled: bool = os.getenv("DEMO_LOGIN_ENABLED", "0") == "1"
    demo_merchant_id: str = os.getenv("DEMO_MERCHANT_ID", "m_mysa")

    # The checkout is a simulator and is not a PCI card-entry integration. Keeping this on
    # rejects every PAN except the documented Visa test number before any session data is
    # written. A production deployment is not allowed to turn this guard off.
    test_card_only: bool = os.getenv("TEST_CARD_ONLY", "1") != "0"

    # Receipt email. With no SMTP host configured the mailer writes to a local outbox
    # instead of sending, so a demo machine with no mail server still shows the shopper
    # exactly what would have landed in their inbox.
    smtp_host: str | None = os.getenv("SMTP_HOST") or None
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_username: str | None = os.getenv("SMTP_USERNAME") or None
    smtp_password: str | None = os.getenv("SMTP_PASSWORD") or None
    smtp_starttls: bool = os.getenv("SMTP_STARTTLS", "1") != "0"
    smtp_timeout_seconds: float = float(os.getenv("SMTP_TIMEOUT_SECONDS", "10"))
    receipt_from_email: str = os.getenv("RECEIPT_FROM_EMAIL", "receipts@sway.demo")
    receipt_from_name: str = os.getenv("RECEIPT_FROM_NAME", "Sway Receipts")
    receipt_outbox_path: Path = Path(os.getenv("RECEIPT_OUTBOX_PATH", ROOT / "var" / "outbox"))

    # "simulator" (default, always safe) or "visa" (real VisaNet Connect sandbox call).
    # Never default this to "visa" — an unreachable or misconfigured sandbox must never
    # silently become the payment path the demo runs on.
    payment_adapter: str = os.getenv("PAYMENT_ADAPTER", "simulator")
    visa_api_base_url: str = os.getenv("VISA_API_BASE_URL", "https://sandbox.api.visa.com")
    visa_endpoint_path: str = os.getenv("VISA_ENDPOINT_PATH", "/acs/v3/payments/authorizations")
    visa_ssl_cert_path: str | None = os.getenv("VISA_SSL_CERT_PATH") or None
    visa_ssl_private_key_path: str | None = os.getenv("VISA_SSL_PRIVATE_KEY_PATH") or None
    visa_ca_bundle_path: str | None = os.getenv("VISA_CA_BUNDLE_PATH") or None
    visa_api_username: str | None = os.getenv("VISA_API_USERNAME") or None
    visa_api_password: str | None = os.getenv("VISA_API_PASSWORD") or None
    visa_mle_key_id: str | None = os.getenv("VISA_MLE_KEY_ID") or None
    visa_mle_private_key_path: str | None = os.getenv("VISA_MLE_PRIVATE_KEY_PATH") or None
    # Visa's own public key/cert, used to encrypt outbound MLE fields (distinct from our
    # private key above, which only decrypts what Visa encrypted back to us). Downloaded
    # from the Encryption section of the Visa Developer Center project, not generated here.
    visa_mle_encrypt_cert_path: str | None = os.getenv("VISA_MLE_ENCRYPT_CERT_PATH") or None
    visa_client_id: str | None = os.getenv("VISA_CLIENT_ID") or None


settings = Settings()


def validate_deployment_settings(config: Settings = settings) -> None:
    """Fail startup when a declared production deployment keeps demo-only escape hatches.

    Local development remains frictionless, but setting ``DEPLOYMENT_ENV=production`` is an
    enforceable contract rather than a comment in a runbook.
    """
    if config.deployment_env not in {"local", "test", "production"}:
        raise RuntimeError("DEPLOYMENT_ENV must be local, test, or production.")
    if config.payment_adapter not in {"simulator", "visa"}:
        raise RuntimeError("PAYMENT_ADAPTER must be simulator or visa.")
    if config.max_request_body_bytes <= 0:
        raise RuntimeError("MAX_REQUEST_BODY_BYTES must be positive.")
    if not config.allowed_hosts:
        raise RuntimeError("ALLOWED_HOSTS must name at least one host.")
    if config.deployment_env != "production":
        return

    errors: list[str] = []
    if config.demo_login_enabled:
        errors.append("DEMO_LOGIN_ENABLED must be 0")
    if config.auto_seed_demo:
        errors.append("AUTO_SEED_DEMO must be 0")
    if config.api_docs_enabled:
        errors.append("API_DOCS_ENABLED must be 0")
    if not config.https_only:
        errors.append("HTTPS_ONLY must be 1")
    if not config.test_card_only:
        errors.append("TEST_CARD_ONLY must be 1")

    for name, url in (("API_BASE_URL", config.api_base_url), ("WEB_BASE_URL", config.web_base_url)):
        parsed = urlparse(url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
        ):
            errors.append(f"{name} must be an explicit https URL without credentials")

    # This is a deny-list value, never a bind address.
    unsafe_hosts = {  # nosec B104
        "localhost",
        "localhost.localdomain",
        "127.0.0.1",
        "::1",
        "[::1]",
        "0.0.0.0",
        "testserver",
    }
    if any("*" in host or host.lower() in unsafe_hosts for host in config.allowed_hosts):
        errors.append("ALLOWED_HOSTS must contain only explicit public hostnames")
    for origin in config.cors_origins:
        parsed = urlparse(origin)
        canonical_origin = f"{parsed.scheme}://{parsed.netloc}"
        if (
            origin == "*"
            or parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or origin.rstrip("/") != canonical_origin
        ):
            errors.append("CORS_ORIGINS may contain only explicit https origins")
            break
    if config.smtp_host and not config.smtp_starttls:
        errors.append("SMTP_STARTTLS must be 1 when SMTP_HOST is configured")

    if errors:
        raise RuntimeError("Unsafe production configuration: " + "; ".join(errors) + ".")

