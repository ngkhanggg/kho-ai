from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import get_newest_adjustment, get_stock, get_table_rows, open_newest_sale, record_sale, TIMEOUT

from helper import open_page, to_number
from modules.sales.helpers.sales_helper import get_sales_buttons, select_many_sale_product


def test_sale_and_inventory_consistent(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The sale contains exactly the 2 products we sold
        wait.until(EC.url_contains("/sales/history"))
        open_newest_sale(driver)
        soldQuantity = {row[1]: int(row[3]) for row in get_table_rows(driver)}
        assert soldQuantity == {products[0]["sku"]: 2, products[1]["sku"]: 1}

        # For each product: sale, stock-out transaction and stock all agree
        for product in products:
            sold = soldQuantity[product["sku"]]
            adjustment = get_newest_adjustment(driver, product["sku"])
            assert adjustment["type"] == "Stock Out"
            assert adjustment["changed"] == -sold
            assert adjustment["current"] == product["stock"] - sold
            assert get_stock(driver, product["sku"]) == product["stock"] - sold

    # Flow
    products = select_many_sale_product(driver)[:2]
    assert len(products) == 2, "This test needs at least 2 products in stock"
    for product in products:
        product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, 2)  # the first product sells 2, the second keeps the default 1

    verify_requirement()


def test_failed_sale_leave_no_record(logged_in):
    driver = logged_in

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The sale is rejected
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p[role='alert']")))

        # No new sale and no new inventory transaction
        open_page(driver, "/sales/history")
        assert get_table_rows(driver) == salesBefore
        open_page(driver, "/inventory/history")
        assert get_table_rows(driver) == inventoryBefore

        # The stock of both products is unchanged, also the one that had enough stock
        for product in products:
            assert get_stock(driver, product["sku"]) == product["stock"]

    # Flow
    open_page(driver, "/sales/history")
    salesBefore = get_table_rows(driver)
    open_page(driver, "/inventory/history")
    inventoryBefore = get_table_rows(driver)

    open_page(driver, "/sales/recording")
    products = select_many_sale_product(driver)[:2]
    assert len(products) == 2, "This test needs at least 2 products in stock"
    for product in products:
        product["tickBox"].click()

    # The first product asks for too many, the second is fine
    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, products[0]["stock"] + 1)

    verify_requirement()