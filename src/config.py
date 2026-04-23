"""Carga credenciales desde .env y expone helpers comunes."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_ENV_PATH)

GRAPH_BASE = "https://graph.facebook.com"


@dataclass(frozen=True)
class MetaConfig:
    access_token: str
    api_version: str
    ad_account_id: str
    fb_page_id: str
    ig_business_account_id: str
    wa_business_account_id: str
    wa_phone_number_id: str
    wa_webhook_verify_token: str
    app_id: str
    app_secret: str
    pixel_id: str

    @property
    def graph_url(self) -> str:
        return f"{GRAPH_BASE}/{self.api_version}"


def _env(key: str, default: str = "") -> str:
    return (os.getenv(key) or default).strip()


def load() -> MetaConfig:
    token = _env("META_ACCESS_TOKEN")
    if not token:
        raise RuntimeError(
            "Falta META_ACCESS_TOKEN en .env. "
            "Copia .env.example a .env y pega el token."
        )
    return MetaConfig(
        access_token=token,
        api_version=_env("META_API_VERSION", "v21.0"),
        ad_account_id=_env("META_AD_ACCOUNT_ID"),
        fb_page_id=_env("FB_PAGE_ID"),
        ig_business_account_id=_env("IG_BUSINESS_ACCOUNT_ID"),
        wa_business_account_id=_env("WA_BUSINESS_ACCOUNT_ID"),
        wa_phone_number_id=_env("WA_PHONE_NUMBER_ID"),
        wa_webhook_verify_token=_env("WA_WEBHOOK_VERIFY_TOKEN"),
        app_id=_env("META_APP_ID"),
        app_secret=_env("META_APP_SECRET"),
        pixel_id=_env("META_PIXEL_ID"),
    )


def mask(secret: str, show: int = 4) -> str:
    """Enmascara un secreto para impresion segura en logs."""
    if not secret:
        return "(vacio)"
    if len(secret) <= show * 2:
        return "*" * len(secret)
    return f"{secret[:show]}...{secret[-show:]}"
