"""2. Inventory integration."""
import pytest
from selenium.webdriver.support import expected_conditions as EC

from pages import InventoryHistoryPage, InventoryListingPage, SalesRecordingPage


def _sell_in_ui(driver, quantities):
    page = SalesRecordingPage(driver).open().select(*quantities)
    tx = page.add_transaction()
    for name, q in quantities.items():
        tx.set_quantity(name, q)
    tx.record_sale()
    tx.wait.until(EC.url_contains("/sales/history"))


def test_stock_decreases_after_sale(shop, driver):
    a = shop.add_product("Instant Noodles", 4500, stock=40)
    b = shop.add_product("Fish Sauce", 38000, stock=12)

    _sell_in_ui(driver, {a.name: 15, b.name: 2})

    assert shop.db.stock(a.id) == 25
    assert shop.db.stock(b.id) == 10
    inv = InventoryListingPage(driver).open()
    assert inv.stock_of(a.name) == 25
    assert inv.stock_of(b.name) == 10
    rec = SalesRecordingPage(driver).open()
    assert rec.available_stock(a.name) == 25


def test_stock_out_transactions_recorded(shop, driver):
    a = shop.add_product("Bread", 18000, stock=9)
    b = shop.add_product("Butter", 52000, stock=4)

    _sell_in_ui(driver, {a.name: 5, b.name: 4})
    (sale_id, *_), = shop.db.sales()

    outs = {pid: row for pid, *row in shop.db.stock_outs()}
    reason = f"Sale recorded for sale_id {sale_id}"
    assert outs == {
        a.id: ["decrease", 9, -5, 4, reason],
        b.id: ["decrease", 4, -4, 0, reason],
    }

    hist = InventoryHistoryPage(driver).open().table_rows()
    stock_out_rows = [r for r in hist if r["Type"] == "Stock Out"]
    shown = {(r["Product"], r["Previous"], r["Changed"], r["Current"]) for r in stock_out_rows}
    assert shown == {(a.name, "9", "-5", "4"), (b.name, "4", "-4", "0")}


def test_inventory_unchanged_when_sale_fails(shop, driver):
    ok = shop.add_product("Eggs", 3000, stock=30)
    short = shop.add_product("Honey", 120000, stock=1)
    before = shop.db.snapshot()

    tx = SalesRecordingPage(driver).open().select(ok.name, short.name).add_transaction()
    tx.set_quantity(ok.name, 10)
    tx.set_quantity(short.name, 2)
    tx.record_sale()
    assert tx.error_text()

    assert shop.db.snapshot() == before
    assert InventoryListingPage(driver).open().stock_of(ok.name) == 30


def test_stock_never_negative(shop, driver):
    p = shop.add_product("Candle", 10000, stock=3)

    _sell_in_ui(driver, {p.name: 3})           # sells out exactly
    assert shop.db.stock(p.id) == 0

    # Sold-out products are not offered on the recording page any more
    assert p.name not in SalesRecordingPage(driver).open().product_names()

    # And the server refuses to go below zero
    for qty in (1, 5):
        r = shop.post_sale([(p, qty, "10000")])
        assert r.status_code in (400, 409), r.text
    assert shop.db.stock(p.id) == 0
    assert all(new >= 0 for *_, new, _ in shop.db.stock_outs())


@pytest.mark.api
def test_concurrent_sales_cannot_oversell(shop):
    from concurrent.futures import ThreadPoolExecutor

    p = shop.add_product("Limited Item", 50000, stock=10)
    with ThreadPoolExecutor(6) as pool:
        codes = list(pool.map(lambda _: shop.post_sale([(p, 3, "50000")]).status_code, range(6)))
    assert codes.count(201) == 3, codes
    assert shop.db.stock(p.id) == 1
    assert sum(q for _, _, q, *_ in shop.db.sale_items()) == 9  