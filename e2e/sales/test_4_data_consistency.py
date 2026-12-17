"""4. Data consistency between sales records and inventory."""
from collections import defaultdict
from decimal import Decimal

import pytest
from selenium.webdriver.support import expected_conditions as EC

from pages import SalesRecordingPage


def assert_consistent(shop, initial_stock):
    """Sales, sale items, stock-out log and stock levels all agree."""
    sales = shop.db.sales()
    items = shop.db.sale_items()
    outs = shop.db.stock_outs()

    sold = defaultdict(int)
    by_sale = defaultdict(list)
    for sale_id, pid, q, price, sub in items:
        assert sub == q * price
        sold[pid] += q
        by_sale[sale_id].append((pid, q))

    for sale_id, total, _ in sales:
        assert by_sale[sale_id], f"sale {sale_id} has no items"
        assert total == sum(sub for s, *_, sub in items if s == sale_id)
        logged = sorted(
            (pid, -chg) for pid, _, _, chg, _, reason in outs
            if reason == f"Sale recorded for sale_id {sale_id}"
        )
        assert logged == sorted(by_sale[sale_id]), f"stock-out log differs for sale {sale_id}"

    assert len(outs) == len(items), "stock-out rows without a matching sale item (or vice versa)"
    for pid, start in initial_stock.items():
        assert shop.db.stock(pid) == start - sold[pid]
        assert shop.db.stock(pid) >= 0


def test_sales_and_inventory_stay_consistent(shop, driver):
    a = shop.add_product("Flour", 22000, stock=30)
    b = shop.add_product("Yeast", 9000, stock=10)
    c = shop.add_product("Salt", 6000, stock=4)
    initial = {a.id: 30, b.id: 10, c.id: 4}

    # Mix of UI sales, API sales and rejected sales
    tx = SalesRecordingPage(driver).open().select(a.name, b.name).add_transaction()
    tx.set_quantity(a.name, 5)
    tx.set_quantity(b.name, 2)
    tx.record_sale()
    tx.wait.until(EC.url_contains("/sales/history"))

    assert shop.post_sale([(a, 10, "22000"), (c, 4, "6000")]).status_code == 201
    assert shop.post_sale([(c, 1, "6000")]).status_code in (400, 409)            # sold out
    assert shop.post_sale([(b, 3, "9000"), (c, 1, "6000")]).status_code in (400, 409)
    assert shop.post_sale([(b, 8, "9000")]).status_code == 201

    assert len(shop.db.sales()) == 3
    assert_consistent(shop, initial)


@pytest.mark.parametrize(
    "case",
    ["insufficient_second_line", "inactive_product", "unknown_product", "invalid_line"],
)
def test_failed_transaction_leaves_nothing_behind(shop, case):
    import uuid

    good = shop.add_product("Good Item", 10000, stock=10)
    other = shop.add_product("Other Item", 20000, stock=1)
    if case == "inactive_product":
        shop.deactivate(other)
    second = {
        "insufficient_second_line": (other, 5, "20000"),
        "inactive_product": (other, 1, "20000"),
        "unknown_product": (uuid.uuid4(), 1, "20000"),
        "invalid_line": (other, 0, "20000"),
    }[case]
    before = shop.db.snapshot()

    r = shop.post_sale([(good, 3, "10000"), second])

    assert 400 <= r.status_code < 500, r.text
    assert shop.db.snapshot() == before


def test_failed_ui_sale_then_retry_records_once(shop, driver):
    p = shop.add_product("Batteries", 35000, stock=4)
    initial = {p.id: 4}
    tx = SalesRecordingPage(driver).open().select(p.name).add_transaction()
    tx.set_quantity(p.name, 6)
    tx.record_sale()
    assert tx.error_text()
    assert shop.db.sales() == []

    tx.set_quantity(p.name, 4)
    tx.record_sale()
    tx.wait.until(EC.url_contains("/sales/history"))
    assert len(shop.db.sales()) == 1
    assert_consistent(shop, initial)


@pytest.mark.parametrize("how", ["native_double_click", "burst_of_clicks"])
def test_repeated_clicks_record_one_sale(shop, driver, how):
    from selenium.webdriver import ActionChains

    p = shop.add_product("Lighter", 8000, stock=10)
    tx = SalesRecordingPage(driver).open().select(p.name).add_transaction()
    btn = tx.record_button()
    if how == "native_double_click":
        ActionChains(driver).double_click(btn).perform()
    else:  # three clicks before React re-renders (impatient user / slow device)
        driver.execute_script("arguments[0].click(); arguments[0].click(); arguments[0].click();", btn)
    tx.wait.until(EC.url_contains("/sales/history"))
    assert len(shop.db.sales()) == 1
    assert shop.db.stock(p.id) == 9