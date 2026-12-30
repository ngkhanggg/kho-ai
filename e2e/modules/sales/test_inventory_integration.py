from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import get_newest_adjustment, get_stock, get_table_rows, record_sale, TIMEOUT

from helper import open_page, to_number
from modules.sales.helpers.inventory_integration_helper import restock
from modules.sales.helpers.sales_helper import get_sales_buttons, select_first_sale_product


def test_inventory_decrease_after_sale(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The sale is saved, and the stock goes down by the quantity sold
        wait.until(EC.url_contains("/sales/history"))
        assert get_stock(driver, product["sku"]) == product["stock"] - 1

    # Flow
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, 1)

    verify_requirement()


def test_stock_out_transaction_recorded(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The newest inventory transaction of this product is the stock-out of our sale
        wait.until(EC.url_contains("/sales/history"))
        assert get_newest_adjustment(driver, product["sku"]) == {
            "type": "Stock Out",
            "previous": product["stock"],
            "changed": -1,
            "current": product["stock"] - 1,
        }

    # Flow
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, 1)

    verify_requirement()


def test_inventory_unchanged_when_sale_fails(logged_in):
    driver = logged_in

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The sale is rejected: an error shows and we stay on the transaction page
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p[role='alert']")))
        assert "/recording/new" in driver.current_url

        # Same stock, and no new inventory transaction
        assert get_stock(driver, product["sku"]) == product["stock"]
        open_page(driver, "/inventory/history")
        assert get_table_rows(driver) == historyBefore

    # Flow
    open_page(driver, "/inventory/history")
    historyBefore = get_table_rows(driver)

    open_page(driver, "/sales/recording")
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, product["stock"] + 1)

    verify_requirement()


def test_inventory_never_negative(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # Selling everything leaves exactly 0
        wait.until(EC.url_contains("/sales/history"))
        assert get_stock(driver, product["sku"]) == 0

    # Flow
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()

    # 1 more than the stock is rejected, then sell exactly all of it
    record_sale(driver, product["stock"] + 1)
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p[role='alert']")))
    record_sale(driver, product["stock"])

    verify_requirement()

    # Put the stock back so the other tests can still sell this product
    restock(driver, product["sku"], product["stock"])