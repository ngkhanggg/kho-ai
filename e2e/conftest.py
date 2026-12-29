"""Shared fixtures for the KhoAI sales/inventory Selenium suite.

Needs the app running (docker compose up, or backend + vite by hand):
  KHOAI_URL     frontend URL          (default http://localhost:5173)
  KHOAI_DB_URL  Postgres URL for checks (default postgresql://khoai:khoaidev@localhost:15432/khoai)
  HEADLESS=0    to watch the browser
  CHROMEDRIVER  path to a chromedriver matching your Chrome (optional)
Every test gets its own freshly registered shop, so tests never share data.
"""
import os
import uuid
from dataclasses import dataclass
from decimal import Decimal

import psycopg
import pytest
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("KHOAI_URL", "http://localhost:5173").rstrip("/")
DB_URL = os.environ.get(
    "KHOAI_DB_URL", "postgresql://khoai:khoaidev@localhost:15432/khoai"
)
PASSWORD = "E2e-Passw0rd-2026!"


# ---------------------------------------------------------------- browser
@pytest.fixture
def driver():
    opts = webdriver.ChromeOptions()
    if os.environ.get("HEADLESS", "1=") != "0":
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1600,1000")
    opts.add_argument("--lang=en-US")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    # CHROMEDRIVER=/path/to/chromedriver if the one Selenium finds does not match Chrome
    service = webdriver.ChromeService(executable_path=os.environ.get("CHROMEDRIVER"))
    d = webdriver.Chrome(options=opts, service=service)
    d.implicitly_wait(0)
    yield d
    d.quit()


# ---------------------------------------------------------------- database
@pytest.fixture(scope="session")
def db():
    conn = psycopg.connect(DB_URL, autocommit=True)
    yield conn
    conn.close()


class Db:
    """Read-only helpers that look at what the backend really wrote."""

    def __init__(self, conn, shop_id):
        self.conn, self.shop_id = conn, shop_id

    def _all(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()

    def stock(self, product_id) -> int:
        return self._all(
            "SELECT stock_quantity FROM inventory_items WHERE product_id=%s",
            product_id,
        )[0][0]

    def sales(self):
        return self._all(
            "SELECT sale_id, total_amount, sale_date FROM sales_records "
            "WHERE shop_id=%s ORDER BY sale_id",
            self.shop_id,
        )

    def sale_items(self, sale_id=None):
        sql = (
            "SELECT si.sale_id, si.product_id::text, si.quantity, si.selling_price, si.subtotal "
            "FROM sale_items si JOIN sales_records s ON s.sale_id=si.sale_id "
            "WHERE s.shop_id=%s"
        )
        args = [self.shop_id]
        if sale_id is not None:
            sql += " AND si.sale_id=%s"
            args.append(sale_id)
        return self._all(sql + " ORDER BY si.sale_item_id", *args)

    def stock_outs(self):
        """Stock-out adjustments written by sales (reason names the sale)."""
        return self._all(
            "SELECT product_id::text, adjustment_type, previous_quantity, quantity_change, "
            "new_quantity, reason FROM inventory_adjustments "
            "WHERE shop_id=%s AND reason LIKE 'Sale recorded%%' ORDER BY created_at, adjustment_id",
            self.shop_id,
        )

    def adjustment_count(self) -> int:
        return self._all(
            "SELECT count(*) FROM inventory_adjustments WHERE shop_id=%s", self.shop_id
        )[0][0]

    def snapshot(self):
        """Everything a sale can touch, to prove a failed sale changed nothing."""
        return {
            "sales": self.sales(),
            "items": self.sale_items(),
            "adjustments": self.adjustment_count(),
            "stock": self._all(
                "SELECT product_id::text, stock_quantity FROM inventory_items "
                "WHERE shop_id=%s ORDER BY product_id",
                self.shop_id,
            ),
        }

    def set_sale_date(self, sale_id, iso_ts):
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE sales_records SET sale_date=%s WHERE sale_id=%s AND shop_id=%s",
                (iso_ts, sale_id, self.shop_id),
            )


# ---------------------------------------------------------------- shop + API
@dataclass
class Product:
    id: str
    name: str
    sku: str
    price: Decimal


class Shop:
    """A fresh account, signed in through the UI. `api` reuses the browser's session cookie."""

    def __init__(self, driver, conn):
        self.driver = driver
        self.email = f"e2e-{uuid.uuid4().hex[:12]}@example.com"
        self.api = requests.Session()
        self.api.headers["Origin"] = BASE_URL  # backend requires same-origin for writes
        self.api.trust_env = False
        r = self.api.post(
            f"{BASE_URL}/api/v1/auth/register",
            json={
                "full_name": "E2E Tester",
                "shop_name": "E2E Shop",
                "email": self.email,
                "password": PASSWORD,
                "confirm_password": PASSWORD,
            },
        )
        assert r.status_code == 201, r.text
        self.shop_id = r.json()["shop_id"]
        self.db = Db(conn, self.shop_id)
        self._sign_in_through_ui()

    def _sign_in_through_ui(self):
        d = self.driver
        d.get(f"{BASE_URL}/signin")
        wait = WebDriverWait(d, 15)
        wait.until(EC.visibility_of_element_located((By.ID, "form-email"))).send_keys(self.email)
        d.find_element(By.ID, "form-password").send_keys(PASSWORD)
        d.find_element(By.CSS_SELECTOR, "button[type=submit]").click()
        wait.until(EC.url_contains("/dashboard"))
        # The session cookie is scoped to /api, so read it through DevTools
        cookies = d.execute_cdp_cmd("Network.getAllCookies", {})["cookies"]
        token = next((c["value"] for c in cookies if c["name"] == "khoai_session"), None)
        assert token, "sign-in did not set the session cookie"
        self.api.cookies.set("khoai_session", token, path="/api")

    def post_sale(self, items):
        """items: [(product_or_id, quantity, price), ...] -> Response."""
        body = {
            "items": [
                {
                    "product_id": p.id if isinstance(p, Product) else str(p),
                    "quantity": q,
                    "selling_price": str(price) if isinstance(price, Decimal) else price,
                }
                for p, q, price in items
            ]
        }
        return self.api.post(f"{BASE_URL}/api/v1/sales", json=body)

    def add_product(self, name, price, stock, sku=None) -> Product:
        sku = sku or f"SKU-{uuid.uuid4().hex[:6].upper()}"
        r = self.api.post(
            f"{BASE_URL}/api/v1/products",
            json={
                "product_name": name,
                "sku": sku,
                "product_category": "E2E",
                "unit_price": str(price),
            },
        )
        assert r.status_code == 201, r.text
        pid = r.json()["product_id"]
        if stock:
            r = self.api.post(
                f"{BASE_URL}/api/v1/inventory/{pid}/adjustments",
                json={"adjustment_type": "set", "quantity": stock, "reason": "e2e seed"},
            )
            assert r.status_code == 201, r.text
        return Product(pid, name, sku, Decimal(str(price)))

    def deactivate(self, product: Product):
        r = self.api.delete(f"{BASE_URL}/api/v1/products/{product.id}")
        assert r.status_code == 204, r.text


@pytest.fixture
def shop(driver, db) -> Shop:
    return Shop(driver, db)