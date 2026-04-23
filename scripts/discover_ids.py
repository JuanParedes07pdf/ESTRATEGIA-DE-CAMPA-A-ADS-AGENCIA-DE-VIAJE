"""Descubre automaticamente los IDs de Meta que necesitas para .env.

Uso:
    python scripts/discover_ids.py

Requisitos previos:
    1. Tener .env con META_ACCESS_TOKEN ya puesto.
    2. pip install -r requirements.txt

Imprime en consola:
    - Cuentas publicitarias a las que el token tiene acceso (META_AD_ACCOUNT_ID).
    - Paginas de Facebook administradas (FB_PAGE_ID).
    - Instagram Business conectado a cada pagina (IG_BUSINESS_ACCOUNT_ID).
    - Cuentas de WhatsApp Business (WA_BUSINESS_ACCOUNT_ID + WA_PHONE_NUMBER_ID).

Al final sugiere las lineas exactas para copiar en .env.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tabulate import tabulate  # noqa: E402

from src import config  # noqa: E402
from src.graph import GraphClient, GraphError  # noqa: E402


def section(title: str) -> None:
    print(f"\n{'=' * 70}\n  {title}\n{'=' * 70}")


def discover_me(client: GraphClient) -> dict:
    me = client.get("me", fields="id,name")
    print(f"Token valido. Usuario/System User: {me.get('name')} (id={me.get('id')})")
    return me


def discover_ad_accounts(client: GraphClient) -> list[dict]:
    section("Cuentas publicitarias (Ads)")
    accounts = list(client.paginate(
        "me/adaccounts",
        fields="id,account_id,name,account_status,currency,timezone_name",
    ))
    if not accounts:
        print("  (ninguna) -> el token no tiene ads_read / ads_management.")
        return []
    rows = [
        [a.get("id"), a.get("name"), a.get("currency"), a.get("timezone_name"),
         a.get("account_status")]
        for a in accounts
    ]
    print(tabulate(rows, headers=["ID (META_AD_ACCOUNT_ID)", "Nombre", "Moneda",
                                   "TZ", "Estado"]))
    return accounts


def discover_pages(client: GraphClient) -> list[dict]:
    section("Paginas de Facebook administradas")
    pages = list(client.paginate(
        "me/accounts",
        fields="id,name,category,instagram_business_account{id,username}",
    ))
    if not pages:
        print("  (ninguna) -> el token no tiene pages_show_list.")
        return []
    rows = []
    for p in pages:
        ig = p.get("instagram_business_account") or {}
        rows.append([
            p.get("id"),
            p.get("name"),
            p.get("category"),
            ig.get("id") or "-",
            f"@{ig['username']}" if ig.get("username") else "-",
        ])
    print(tabulate(rows, headers=["FB_PAGE_ID", "Nombre", "Categoria",
                                   "IG_BUSINESS_ACCOUNT_ID", "IG handle"]))
    return pages


def discover_whatsapp(client: GraphClient) -> list[dict]:
    section("Cuentas de WhatsApp Business (WABA)")
    try:
        businesses = list(client.paginate("me/businesses", fields="id,name"))
    except GraphError as e:
        print(f"  No se pudo listar Businesses: {e}")
        return []
    if not businesses:
        print("  (ninguno) -> el token no tiene business_management.")
        return []

    found: list[dict] = []
    for b in businesses:
        bid = b["id"]
        print(f"\n  Business: {b.get('name')} (id={bid})")
        try:
            wabas = list(client.paginate(
                f"{bid}/client_whatsapp_business_accounts",
                fields="id,name,currency,timezone_id",
            ))
            wabas += list(client.paginate(
                f"{bid}/owned_whatsapp_business_accounts",
                fields="id,name,currency,timezone_id",
            ))
        except GraphError as e:
            print(f"    Error listando WABAs: {e}")
            continue
        if not wabas:
            print("    (sin WABAs)")
            continue
        for waba in wabas:
            waba_id = waba["id"]
            try:
                numbers = list(client.paginate(
                    f"{waba_id}/phone_numbers",
                    fields="id,display_phone_number,verified_name,quality_rating",
                ))
            except GraphError as e:
                print(f"    WABA {waba_id}: error listando numeros: {e}")
                continue
            rows = [
                [waba_id, waba.get("name"), n.get("id"),
                 n.get("display_phone_number"), n.get("verified_name"),
                 n.get("quality_rating")]
                for n in numbers
            ]
            print(tabulate(rows, headers=["WA_BUSINESS_ACCOUNT_ID", "Nombre WABA",
                                           "WA_PHONE_NUMBER_ID", "Numero",
                                           "Verificado como", "Calidad"]))
            found.extend(numbers)
    return found


def suggest_env(ad_accounts, pages, wa_numbers) -> None:
    section("Sugerencia de .env (copia los valores que te correspondan)")
    ad_id = ad_accounts[0].get("id") if ad_accounts else "act_XXXXXXXXXX"
    page = pages[0] if pages else {}
    ig = (page.get("instagram_business_account") or {}).get("id", "")
    wa_num = wa_numbers[0] if wa_numbers else {}
    print(f"META_AD_ACCOUNT_ID={ad_id}")
    print(f"FB_PAGE_ID={page.get('id', '')}")
    print(f"IG_BUSINESS_ACCOUNT_ID={ig}")
    print(f"WA_PHONE_NUMBER_ID={wa_num.get('id', '')}")
    print("# WA_BUSINESS_ACCOUNT_ID: copialo de la tabla de WhatsApp de arriba.")


def main() -> int:
    try:
        cfg = config.load()
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    print(f"Token cargado: {config.mask(cfg.access_token)}")
    print(f"API version:   {cfg.api_version}")
    client = GraphClient(cfg)
    try:
        discover_me(client)
        ad_accounts = discover_ad_accounts(client)
        pages = discover_pages(client)
        wa_numbers = discover_whatsapp(client)
        suggest_env(ad_accounts, pages, wa_numbers)
    except GraphError as e:
        print(f"\nERROR de Graph API: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
