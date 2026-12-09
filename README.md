# KhoAI - Smart Inventory Management & Demand Planning

KhoAI is a management and demand planning application designed for small and medium-sized retailers. It helps business owners make better inventory decisions by transforming historical sales data into demand forecasts, stock insights, and reorder recommendations.

## Project Team

| Member | Role |
| ------ | ---- |
| Chu Nguyen Khang | Project Manager, Data Scientist |
| Nguyen Ngoc Thanh Ha | UI/UX Designer, Frontend Developer |
| Bach Dinh Hien | Frontend Developer, Tester |
| Vu Dam Khanh Hung | Product Owner, Backend Developer |
| Ly Du Tuan | Backend Developer |

## Key Features

- **Inventory Management:** Track stock levels, manage products, and record inventory transactions.
- **Sales Management:** Record sales, monitor sales history, and automatically update inventory.
- **Demand Forecasting:** Analyze historical sales data to identify demand patterns and forecast future demand, including seasonal fluctuations.
- **Smart Order Recommendations:** Suggest reorder quantites based on forecasted demand and current stock levels.
- **Analytics Dashboard:** Visualize sales performance, inventory levels, and demand trends.
- **Data Import & Export:** Import and export inventory and sales data through CSV and Excel files.
- **Stock Alerts:** Indentify low-stock and overstock items.

## Tech Stack

**Frontend**

![React](https://img.shields.io/badge/react-%2320232a.svg?style=for-the-badge&logo=react&logoColor=%2361DAFB)
![TypeScript](https://img.shields.io/badge/typescript-%23007ACC.svg?style=for-the-badge&logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/vite-%23646CFF.svg?style=for-the-badge&logo=vite&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/tailwindcss-%2338B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white)

**Backend & Data Science**

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Pandas](https://img.shields.io/badge/pandas-%23150458.svg?style=for-the-badge&logo=pandas&logoColor=white)

**Database & Deployment**

![Postgres](https://img.shields.io/badge/postgres-%23316192.svg?style=for-the-badge&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)
![AWS](https://custom-icon-badges.demolab.com/badge/AWS-%23FF9900.svg?style=for-the-badge&logo=aws&logoColor=white)

## Run locally

Install Docker with Compose and run the following from the repository root.

On macOS or Linux:

```sh
cp -n .env.example .env
docker compose up --build --wait
```

On Windows PowerShell with Docker Desktop running Linux containers:

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
docker compose up --build --wait
```

Compose starts PostgreSQL, applies the Alembic migrations, imports the two demo
products when `KHOAI_SEED_DEMO=1`, and waits for the API before starting the
frontend. Sign in as `demo@example.com` with `KhoAI-Demo-2026!` and open Products.
If you already have a `.env` from an earlier checkout, add `KHOAI_SEED_DEMO=1`
to opt into automatic demo data. Set it to `0` for a local stack without automatic
demo imports.

- Frontend: <http://localhost:5173>
- API docs: <http://localhost:8000/docs>
- API health: <http://localhost:5173/api/health> (through the Vite proxy)

When `.env` has no `JWT_SECRET_KEY`, the backend generates a random signing
secret at startup and you will need to sign in again after a backend restart.
You can keep a private `JWT_SECRET_KEY` in `.env` to retain local sessions.
Run `docker compose down` to stop the stack while keeping local database data.
To run a second checkout alongside the default stack, set `POSTGRES_PORT=15433`,
`BACKEND_PORT=8001`, and `FRONTEND_PORT=5174` in its `.env` before starting Compose.
Use the configured host ports in your browser and PostgreSQL client.

To connect from a PostgreSQL client such as a VS Code extension, use host
`127.0.0.1`, port `15432` (or `POSTGRES_PORT` in `.env`), database `khoai`,
user `khoai`, and the value of `POSTGRES_PASSWORD` in `.env`.

`frontend/` is the React, TypeScript, Vite and Tailwind application.
`backend/app/` holds the FastAPI entry point and SQLAlchemy models.
`backend/migrations/` holds the PostgreSQL schema migrations.

The schema allows one Owner account per shop and enforces case-insensitive email
uniqueness. Registration creates the shop and its Owner in one transaction.
See [Auth sessions](#auth-sessions) for login and session behavior.

### Enable H&M product images

The app runs without AWS credentials and shows placeholders for unavailable
images. To enable the private S3 images locally, set these values in your
gitignored `.env` file. Use the read-only credentials assigned to you for
`s3:GetObject` under `hm/images/`. If they are temporary credentials, also set
`AWS_SESSION_TOKEN`.

```dotenv
KHOAI_IMAGE_BUCKET=rmit-2026c-isys2101-khoai
AWS_DEFAULT_REGION=ap-southeast-1
AWS_ACCESS_KEY_ID=<read-only access key ID>
AWS_SECRET_ACCESS_KEY=<read-only secret access key>
```

Run `docker compose up --build` after updating `.env`. Open Products in
the demo account and check SKUs `0108775015` and `0108775044`. Each should have
its own image in the product detail panel. If images are missing, confirm the backend
starts with your updated configuration and check `docker compose logs backend`.
On AWS, the SDK can use the backend instance role with the same read permission.
Rows imported before image support keep their existing values. Use a fresh
demo database to verify the sample images without clearing existing rows.

### Manage demo product and inventory data

The startup import adds the two sample SKUs when they are missing from the demo
shop and preserves existing products and inventory changes. New imports record
the S3 object key. Rows seeded before image support keep their existing values,
so previously imported products without object keys still show placeholders.
A fresh local Compose project seeds the two sample images without changing the
existing project's database.

For custom SKU lists or the full catalog, use the demo data menu from the
repository root:

```sh
docker compose exec backend python -m scripts.seed_demo_data
```

1. **Import selected SKUs.** Enter space-separated SKUs or press Enter for the two samples.
2. **Import all data.** Load the full Parquet dataset. This can take a few minutes.
3. **Clear demo data.** Typing `CLEAR` deletes all products, stock and history in
   the demo shop, including manual edits. The demo account and shop remain.
   If `KHOAI_SEED_DEMO=1`, the two samples are added again on the next backend startup.

Imports read `products_v2.parquet`, `inventory.parquet` and
`inventory_transactions.parquet` from the read-only `data/processed/` mount.
To import the two samples on demand without using the menu, run
`docker compose exec -T backend python -m scripts.seed_demo_data --apply`.

| SKU | Product | Stock quantity | History rows |
| --- | --- | ---: | ---: |
| `0108775015` | Strap top | 17 | 27 |
| `0108775044` | Strap top | 88 | 22 |

`GET /api/v1/inventory/{product_id}` shows the stock snapshot.
`GET /api/v1/inventory/{product_id}/adjustments` shows the imported history with
`user_id: null`. New adjustments made through the app include the signed-in
user's ID.

### Inventory transactions

A successful stock adjustment updates `inventory_items.stock_quantity` and
inserts one row into `inventory_adjustments` in the same database transaction.
An adjustment that would make stock negative is rejected before either change
is saved. Later adjustments add new rows and preserve earlier entries.

| Field | Meaning |
| --- | --- |
| `adjustment_id` | Unique ID of the history entry. |
| `product_id` | Identifies the stock record in `inventory_items`. |
| `shop_id` | Identifies the shop that owns the adjustment. |
| `user_id` | Identifies the user who made the adjustment. It can be null for imported history. |
| `adjustment_type` | `increase` adds units, `decrease` removes units, and `set` replaces the current quantity with the submitted quantity. |
| `previous_quantity` | Stock quantity before the adjustment. |
| `new_quantity` | Stock quantity after the adjustment. |
| `quantity_change` | Signed difference calculated as `new_quantity - previous_quantity`. |
| `reason` | Explanation recorded for the adjustment. |
| `created_at` | Timestamp when the adjustment was recorded. |

For example, correcting stock from 12 to 8 records a `set` adjustment with
`previous_quantity = 12`, `new_quantity = 8`, and `quantity_change = -4`.

### Auth sessions

Call auth endpoints through the same origin as the frontend using relative `/api`
URLs. Vite proxies these requests to FastAPI during local development.

- `POST /api/v1/auth/login` sets a 30-minute `HttpOnly` session cookie and returns
  `expires_in` and `message`. The browser stores and sends the cookie automatically.
- On page load or reload, call `GET /api/v1/auth/session`. Use the returned user,
  shop, email, and expiry on `200`, or show sign-in on `401`. Checking the session
  does not extend its lifetime.
- `POST /api/v1/auth/logout` returns `204`, revokes the current token in PostgreSQL,
  and removes the session cookie. Other sessions for the same account stay active.

Login and cookie-authenticated writes require a matching `Origin` header for CSRF
protection. The browser sends it on these POST requests. Use HTTPS outside local
development. A reverse proxy should preserve the public host and forward the
public scheme to FastAPI through a trusted proxy configuration.

Previously issued Bearer tokens remain usable until expiry or revocation.

Session revocations are stored in PostgreSQL through the Compose migrations.
Use `require_active_session` for new protected routes so they honor logout.
