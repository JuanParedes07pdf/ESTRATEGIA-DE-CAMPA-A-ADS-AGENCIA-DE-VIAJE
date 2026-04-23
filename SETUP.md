# Setup de integracion Meta (Ads + Instagram + WhatsApp)

Guia rapida para conectar este repo a tu cuenta de Meta y empezar a leer metricas y publicar.

## 1. Requisitos

- **Python 3.10+** instalado (`python --version`).
- **Cuenta de Meta Business** con acceso a la pagina de Facebook `Descubrela Travel` y al Instagram `@descubrelatravel`.
- **System User** en Business Manager con un **token de larga duracion** (NO uses el token temporal del Graph Explorer — expira en 1-2 horas).

## 2. Generar el token correcto

1. Abre https://business.facebook.com/settings/system-users
2. Crea (o selecciona) un System User con rol **Admin**.
3. Boton **Generar token nuevo**. Elige:
   - **App:** la app de Meta de la agencia (crea una en https://developers.facebook.com/apps si no existe).
   - **Caducidad:** Nunca (solo disponible para System Users).
   - **Permisos minimos:**
     - `ads_read`, `ads_management`
     - `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`
     - `instagram_basic`, `instagram_content_publish`, `instagram_manage_insights`
     - `business_management`
     - `whatsapp_business_management`, `whatsapp_business_messaging`
4. Copia el token **una sola vez** (no se puede volver a ver).
5. En Business Manager → **Cuentas** → asigna al System User las cuentas: Ads account, pagina FB, WhatsApp Business Account.

## 3. Instalar dependencias

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 4. Configurar .env

```bash
cp .env.example .env
```

Abre `.env` y pon **solo** `META_ACCESS_TOKEN` por ahora. Los demas IDs los descubre el siguiente paso.

> Verifica que el `.env` esta ignorado:
> ```bash
> git check-ignore -v .env
> # debe responder: .gitignore:2:.env  .env
> ```

## 5. Descubrir IDs automaticamente

```bash
python scripts/discover_ids.py
```

El script lista todas las cuentas publicitarias, paginas de Facebook, cuentas de Instagram Business y numeros de WhatsApp a los que el token tiene acceso, y al final imprime las lineas exactas de `.env` para copiar. Pega esas lineas en tu `.env`.

## 6. Probar la conexion

```bash
python scripts/test_connection.py
```

Salida esperada: una linea `[OK]` por cada recurso. Si alguna da `[FAIL]`, el token no tiene permisos sobre ese recurso (vuelve al paso 2 y revisa).

## 7. Siguientes modulos (aun por construir)

- `src/ads/insights.py` — lectura de metricas (CTR, CPM, CPC, conversaciones por WhatsApp, CAC).
- `src/ads/reports.py` — reporte diario/semanal en Markdown y CSV.
- `src/instagram/publish.py` — publicar foto / carrusel / reel al feed.
- `src/whatsapp/send.py` — envio de plantillas aprobadas.

Dime cual necesitas primero y lo construyo.

## Seguridad

- **Nunca** pegues el token en mensajes, commits, issues o screenshots.
- Si lo filtras: revocalo inmediato en https://business.facebook.com/settings/system-users y genera uno nuevo.
- El `.env` es local. Si cambias de maquina, copialo por canal seguro (no por email sin cifrar, no por Slack publico).
