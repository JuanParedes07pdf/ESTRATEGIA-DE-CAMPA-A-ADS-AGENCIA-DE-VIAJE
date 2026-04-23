"""Valida que el token y los IDs del .env funcionan.

Uso:
    python scripts/test_connection.py

Ejecuta una llamada ligera contra cada recurso configurado y reporta
OK/FAIL. No escribe ni modifica nada.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config  # noqa: E402
from src.graph import GraphClient, GraphError  # noqa: E402


def check(label: str, fn) -> bool:
    try:
        result = fn()
        print(f"  [OK]   {label}: {result}")
        return True
    except GraphError as e:
        print(f"  [FAIL] {label}: {e}")
        return False
    except Exception as e:  # noqa: BLE001
        print(f"  [FAIL] {label}: {e}")
        return False


def main() -> int:
    try:
        cfg = config.load()
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    print(f"Token:        {config.mask(cfg.access_token)}")
    print(f"API version:  {cfg.api_version}\n")
    client = GraphClient(cfg)
    passed = 0
    total = 0

    def record(label: str, fn) -> None:
        nonlocal passed, total
        total += 1
        if check(label, fn):
            passed += 1

    record(
        "Token (me)",
        lambda: client.get("me", fields="id,name").get("name", "?"),
    )

    if cfg.ad_account_id:
        record(
            f"Ad Account {cfg.ad_account_id}",
            lambda: client.get(
                cfg.ad_account_id,
                fields="name,currency,account_status",
            ).get("name", "?"),
        )
    else:
        print("  [skip] Ad Account (META_AD_ACCOUNT_ID vacio)")

    if cfg.fb_page_id:
        record(
            f"Facebook Page {cfg.fb_page_id}",
            lambda: client.get(cfg.fb_page_id, fields="name,category").get("name", "?"),
        )
    else:
        print("  [skip] Facebook Page (FB_PAGE_ID vacio)")

    if cfg.ig_business_account_id:
        record(
            f"Instagram Business {cfg.ig_business_account_id}",
            lambda: "@" + client.get(
                cfg.ig_business_account_id,
                fields="username,followers_count",
            ).get("username", "?"),
        )
    else:
        print("  [skip] Instagram Business (IG_BUSINESS_ACCOUNT_ID vacio)")

    if cfg.wa_phone_number_id:
        record(
            f"WhatsApp number {cfg.wa_phone_number_id}",
            lambda: client.get(
                cfg.wa_phone_number_id,
                fields="display_phone_number,verified_name",
            ).get("display_phone_number", "?"),
        )
    else:
        print("  [skip] WhatsApp number (WA_PHONE_NUMBER_ID vacio)")

    print(f"\nResultado: {passed}/{total} recursos validos.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
