from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys

from conftest import TIMEOUT
from helper import open_page, to_number
from modules.sales.helpers.sales_helper import select_first_sale_product, select_many_sale_product, get_sales_buttons

def test_record_sale_contain_single_product(logged_in):
    driver = logged_in
    open_page(logged_in, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # Make sure move to the transaction page, table exits, and table only have 1 item.
            wait.until(EC.url_contains("/recording/new"))
            wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))
            wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "table tbody tr")) == 1)
            wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Record Sale']"))).click()
    
        # Clicking on Record Sale leads to the sale history page to see result
            assert wait.until(EC.url_contains("/sales/history"))

    # Flow
    firstProduct = select_first_sale_product(driver)
    firstProduct["tickBox"].click()

    transactionButtonEl = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Add a transaction']")))
    transactionButtonEl.click()

    verify_requirement()

def test_record_sale_contain_many_product(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement(expected_count):
        # Make sure move to the transaction page, table exists, and table has every selected item.
        wait.until(EC.url_contains("/recording/new"))
        wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))
        wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "table tbody tr")) == expected_count)
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Record Sale']"))).click()

        # Clicking on Record Sale leads to the sale history page to see result
        wait.until(EC.url_contains("/sales/history"))

    # Flow
    products = select_many_sale_product(driver)
    assert len(products) > 1, "This test needs at least 2 products in stock"

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)

    selectAllProduct.click()
    addTransBtn.click()

    verify_requirement(len(products))

def test_subtotal_equal_total(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement(expected_count):
        # Make sure move to the transaction page, and table has every selected item.
        wait.until(EC.url_contains("/recording/new"))
        wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "table tbody tr")) == expected_count)

        # The subtotals of all rows add up to the total
        subtotals = driver.find_elements(By.CSS_SELECTOR, "table tbody tr td:nth-child(5)")
        total = driver.find_element(By.CSS_SELECTOR, "table tfoot td:nth-child(5)")
        assert sum(to_number(s.text) for s in subtotals) == to_number(total.text)

    # Flow
    products = select_many_sale_product(driver)
    assert len(products) > 1, "This test needs at least 2 products in stock"

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    selectAllProduct.click()
    addTransBtn.click()

    verify_requirement(len(products))

def test_sale_exceed_stock_rejected(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    def verify_requirement():
        # The sale is rejected: an error shows and we stay on the transaction page
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p[role='alert']")))
        assert "/recording/new" in driver.current_url

    # Flow
    product = select_first_sale_product(driver)
    product["tickBox"].click()

    searchBox, addTransBtn, selectAllProduct = get_sales_buttons(driver)
    addTransBtn.click()
    wait.until(EC.url_contains("/recording/new"))

    # Enter 1 more than the available stock
    quantity = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "table tbody input[type='number']")))
    quantity.send_keys(Keys.CONTROL, "a")
    quantity.send_keys(str(product["stock"] + 1))

    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Record Sale']"))).click()

    verify_requirement()