from datetime import datetime, timedelta, timezone

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import get_table_rows, open_newest_sale, record_sale, TIMEOUT

from helper import open_page, to_number
from modules.sales.helpers.sales_helper import get_sales_buttons, select_first_sale_product
from modules.sales.helpers.sales_history_helper import get_sale_ids, set_date_filter, sign_up_new_account, to_price

# The app filters by whole days in Vietnam time
TODAY = datetime.now(timezone(timedelta(hours=7))).date()
YESTERDAY = TODAY - timedelta(days=1)
TOMORROW = TODAY + timedelta(days=1)


@pytest.fixture
def new_account():
    # A separate browser, so the account used by logged_in is not signed out
    driver = webdriver.Chrome()
    sign_up_new_account(driver)
    yield driver
    driver.quit()


def test_new_sale_appear_in_history(logged_in):
    driver = logged_in

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The new sale is the first row, and it was not there before
        wait.until(EC.url_contains("/sales/history"))
        open_page(driver, "/sales/history")
        saleId, date, itemCount, total = get_table_rows(driver)[0]
        assert saleId not in idsBefore
        assert itemCount == "1"
        assert to_number(total) == product["price"]

    # Flow
    open_page(driver, "/sales/history")
    idsBefore = get_sale_ids(driver)

    open_page(driver, "/sales/recording")
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, 1)

    verify_requirement()


def test_transaction_detail_show_correct_product(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The detail page shows the one product we sold
        wait.until(EC.url_contains("/sales/history"))
        open_newest_sale(driver)
        items = get_table_rows(driver)
        assert len(items) == 1

        name, sku, price, quantity, subtotal = items[0]
        assert name == product["name"]
        assert sku == product["sku"]
        assert to_number(price) == product["price"]
        assert quantity == "2"
        assert to_price(subtotal) == to_price(price) * 2

        total = driver.find_element(By.CSS_SELECTOR, "table tfoot td:last-child")
        assert to_price(total.text) == to_price(subtotal)

    # Flow
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, 2)

    verify_requirement()


def test_date_filter_return_expected_records(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        wait.until(EC.url_contains("/sales/history"))
        open_page(driver, "/sales/history")
        saleId = get_sale_ids(driver)[0]

        # Up to yesterday: today's sale is hidden
        set_date_filter(driver, "To: ", YESTERDAY)
        wait.until(lambda d: saleId not in get_sale_ids(d))

        # From today to today: today's sale is back
        set_date_filter(driver, "To: ", TODAY)
        set_date_filter(driver, "From: ", TODAY)
        wait.until(lambda d: saleId in get_sale_ids(d))

    # Flow
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, 1)

    verify_requirement()


def test_empty_history_show_message(new_account):
    driver = new_account

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # A new account sees the empty message and a link to record its first sale
        wait.until(EC.visibility_of_element_located((By.XPATH, "//h2[normalize-space()='No sales recorded yet']")))
        wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "Record a sale"))).click()
        wait.until(EC.url_contains("/sales/recording"))

    # Flow
    open_page(driver, "/sales/history")

    verify_requirement()


def test_no_matching_result_show_message(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The message shows, and Clear Filters brings the sales back
        wait.until(EC.visibility_of_element_located((By.XPATH, "//h2[normalize-space()='No transactions match your filters']")))
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Clear Filters']"))).click()
        wait.until(lambda d: get_sale_ids(d) == idsBefore)

    # Flow
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    record_sale(driver, 1)
    wait.until(EC.url_contains("/sales/history"))

    # No sale can be recorded in the future
    open_page(driver, "/sales/history")
    idsBefore = get_sale_ids(driver)
    set_date_filter(driver, "From: ", TOMORROW)

    verify_requirement()