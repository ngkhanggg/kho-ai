"""1. Sales recording."""
from decimal import Decimal

import pytest
from selenium.webdriver.support import expected_conditions as EC

from pages import SalesRecordingPage, SalesHistoryPage


def test_record_sale_with_one_product(shop, driver):
    coffee = shop.add_product("Coffee Beans", 25000, stock=10)

    tx = SalesRecordingPage(driver).open().select(coffee.name).add_transaction()
    tx.set_quantity(coffee.name, 3)
    tx.record_sale()
    tx.wait.until(EC.url_contains("/sales/history"))

    sales = shop.db.sales()
    assert len(sales) == 1
    sale_id, total, _ = sales[0]
    assert total == Decimal("75000.00")
    assert shop.db.sale_items(sale_id) == [
        (sale_id, coffee.id, 3, Decimal("25000.00"), Decimal("75000.00"))
    ]


def test_record_sale_with_multiple_products(shop, driver):
    a = shop.add_product("Green Tea", 12000, stock=20)
    b = shop.add_product("Milk Carton", 31500.50, stock=8)
    c = shop.add_product("Rice Bag", 180000, stock=5)

    tx = SalesRecordingPage(driver).open().select(a.name, b.name, c.name).add_transaction()
    tx.set_quantity(a.name, 4)
    tx.increase(b.name, 2)        # 1 -> 3 with the + button
    tx.record_sale()
    tx.wait.until(EC.url_contains("/sales/history"))

    (sale_id, total, _), = shop.db.sales()
    items = {pid: (q, price, sub) for _, pid, q, price, sub in shop.db.sale_items(sale_id)}
    assert items == {
        a.id: (4, Decimal("12000.00"), Decimal("48000.00")),
        b.id: (3, Decimal("31500.50"), Decimal("94501.50")),
        c.id: (1, Decimal("180000.00"), Decimal("180000.00")),
    }
    assert total == Decimal("322501.50")


def test_subtotals_and_total_shown_while_recording(shop, driver):
    a = shop.add_product("Pencil", 3500, stock=50)
    b = shop.add_product("Notebook", 22750.25, stock=50)

    tx = SalesRecordingPage(driver).open().select(a.name, b.name).add_transaction()
    assert tx.line(a.name)["subtotal"] == Decimal("3500")
    assert tx.total() == Decimal("26250.25")

    tx.set_quantity(a.name, 7)
    tx.set_quantity(b.name, 3)
    assert tx.line(a.name) == {"sku": a.sku, "unit_price": Decimal("3500"), "subtotal": Decimal("24500")}
    assert tx.line(b.name)["subtotal"] == Decimal("68250.75")
    assert tx.total() == Decimal("92750.75")

    tx.record_sale()
    tx.wait.until(EC.url_contains("/sales/history"))
    (sale_id, total, _), = shop.db.sales()
    assert total == Decimal("92750.75")
    # Every stored subtotal is quantity x price, and they add up to the total
    items = shop.db.sale_items(sale_id)
    assert all(sub == q * price for _, _, q, price, sub in items)
    assert sum(sub for *_, sub in items) == total


@pytest.mark.parametrize("typed, shown", [("0", "1"), ("-5", "1"), ("abc", "1"), ("2.7", "2")])
def test_ui_coerces_invalid_quantity(shop, driver, typed, shown):
    p = shop.add_product("Soap", 9000, stock=10)
    tx = SalesRecordingPage(driver).open().select(p.name).add_transaction()
    tx.set_quantity(p.name, typed)
    assert tx.quantity(p.name) == shown
    assert tx.line(p.name)["subtotal"] == Decimal(9000) * int(shown)


@pytest.mark.api
@pytest.mark.parametrize("quantity", [0, -1, 1.5, "abc", None])
def test_api_rejects_invalid_quantity(shop, quantity):
    p = shop.add_product("Shampoo", 45000, stock=10)
    before = shop.db.snapshot()
    r = shop.post_sale([(p, quantity, "45000")])
    assert r.status_code == 422, r.text
    assert shop.db.snapshot() == before


@pytest.mark.api
@pytest.mark.parametrize("price", ["-1", "-0.01", "abc", "12.345", "99999999999.00", None])
def test_api_rejects_invalid_selling_price(shop, price):
    # The transaction page has no price field (it always sends the product's
    # unit price), so invalid prices can only reach the server through the API.
    p = shop.add_product("Towel", 60000, stock=10)
    before = shop.db.snapshot()
    r = shop.post_sale([(p, 1, price)])
    assert r.status_code == 422, r.text
    assert shop.db.snapshot() == before


def test_sale_exceeding_stock_is_rejected_in_ui(shop, driver):
    p = shop.add_product("Olive Oil", 150000, stock=2)
    tx = SalesRecordingPage(driver).open().select(p.name).add_transaction()
    before = shop.db.snapshot()

    tx.set_quantity(p.name, 3)
    tx.record_sale()

    assert tx.error_text(), "an error message should be shown"
    assert "/sales/recording/new" in driver.current_url, "should stay on the transaction page"
    assert shop.db.snapshot() == before


@pytest.mark.api
def test_sale_exceeding_stock_across_duplicate_lines_is_rejected(shop):
    p = shop.add_product("Sugar", 20000, stock=10)
    before = shop.db.snapshot()
    r = shop.post_sale([(p, 6, "20000"), (p, 6, "20000")])
    assert r.status_code in (400, 409), r.text
    assert shop.db.snapshot() == before


def test_new_sale_lands_on_history(shop, driver):
    p = shop.add_product("Tissue", 15000, stock=5)
    tx = SalesRecordingPage(driver).open().select(p.name).add_transaction()
    tx.record_sale()
    tx.wait.until(EC.url_contains("/sales/history"))
    (sale_id, *_), = shop.db.sales()
    SalesHistoryPage(driver).wait_for_ids([sale_id])