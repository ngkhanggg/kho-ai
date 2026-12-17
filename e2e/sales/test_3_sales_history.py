"""3. Sales history."""
from decimal import Decimal

from pages import SaleDetailPage, SalesHistoryPage


def test_new_sales_appear_newest_first(shop, driver):
    p = shop.add_product("Water", 5000, stock=100)
    q = shop.add_product("Juice", 17000, stock=100)
    ids = []
    for items in ([(p, 2, "5000")], [(p, 1, "5000"), (q, 3, "17000")]):
        r = shop.post_sale(items)
        assert r.status_code == 201, r.text
        ids.append(r.json()["sale_id"])

    page = SalesHistoryPage(driver).open()
    page.wait_for_ids(ids[::-1])
    rows = {int(r["Transaction ID"]): r for r in page.rows()}
    assert rows[ids[0]]["Number of Items"] == "1"
    assert rows[ids[0]]["Total Sale Amount"] == "10,000"
    assert rows[ids[1]]["Number of Items"] == "2"
    assert rows[ids[1]]["Total Sale Amount"] == "56,000"


def test_transaction_details_show_product_information(shop, driver):
    a = shop.add_product("Ground Coffee", 85000, stock=10, sku="GC-250")
    b = shop.add_product("Condensed Milk", 26500.5, stock=10, sku="CM-380")
    r = shop.post_sale([(a, 2, "85000"), (b, 3, "26500.50")])
    sale_id = r.json()["sale_id"]

    detail = SalesHistoryPage(driver).open().open_sale(sale_id)
    assert detail.field("Transaction ID") == str(sale_id)
    items = {i["Product"]: i for i in detail.items()}
    assert set(items) == {a.name, b.name}
    assert items[a.name]["SKU"] == "GC-250"
    assert Decimal(items[a.name]["Unit Price"]) == Decimal("85000")
    assert items[a.name]["Quantity"] == "2"
    assert Decimal(items[a.name]["Subtotal"]) == Decimal("170000")
    assert items[b.name]["SKU"] == "CM-380"
    assert Decimal(items[b.name]["Unit Price"]) == Decimal("26500.5")
    assert items[b.name]["Quantity"] == "3"
    assert Decimal(items[b.name]["Subtotal"]) == Decimal("79501.5")
    assert detail.total() == Decimal("249501.5")


def test_unknown_transaction_shows_not_found(shop, driver):
    page = SaleDetailPage(driver).open(999999999)
    assert page.has_heading("Transaction not found")


def _three_dated_sales(shop):
    p = shop.add_product("Dated Item", 1000, stock=100)
    ids = [shop.post_sale([(p, n, "1000")]).json()["sale_id"] for n in (1, 2, 3)]
    # The UI filters by whole days in Vietnam time (+07:00)
    shop.db.set_sale_date(ids[0], "2026-01-10T12:00:00+07:00")
    shop.db.set_sale_date(ids[1], "2026-02-01T00:30:00+07:00")   # 17:30 UTC on Jan 31
    shop.db.set_sale_date(ids[2], "2026-02-28T23:30:00+07:00")
    return ids


def test_date_filter_returns_expected_records(shop, driver):
    jan, feb1, feb28 = _three_dated_sales(shop)
    page = SalesHistoryPage(driver).open()
    page.wait_for_ids([feb28, feb1, jan])

    page.set_from("2026-02-01").wait_for_ids([feb28, feb1])
    page.set_to("2026-02-01").wait_for_ids([feb1])
    page.set_to("2026-02-28").wait_for_ids([feb28, feb1])
    page.set_from("2026-01-10").set_to("2026-01-10")
    page.wait_for_ids([jan])


def test_reversed_date_range_is_refused(shop, driver):
    _three_dated_sales(shop)
    page = SalesHistoryPage(driver).open()
    page.set_to("2026-01-31")
    page.set_from("2026-02-15")
    toast = page._xp("//*[@role='status' or @role='alert'][contains(., 'Invalid date range')]")
    assert toast.is_displayed()
    assert page.from_value() == ""


def test_empty_history(shop, driver):
    page = SalesHistoryPage(driver).open()
    assert page.has_heading("No sales recorded yet")
    link = page._xp("//a[normalize-space()='Record a sale']")
    link.click()
    page.wait.until(lambda d: d.current_url.endswith("/sales/recording"))


def test_no_matching_results(shop, driver):
    jan, feb1, feb28 = _three_dated_sales(shop)
    page = SalesHistoryPage(driver).open()
    page.set_from("2025-06-01").set_to("2025-06-30")
    assert page.has_heading("No transactions match your filters")
    page.button("Clear Filters").click()
    page.wait_for_ids([feb28, feb1, jan])