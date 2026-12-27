from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from conftest import open_page, to_number, TIMEOUT, select_first_sale_product

def test_record_sale_contain_single_product(logged_in):
    driver = logged_in
    open_page(logged_in, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "table tbody input[type='checkbox']"))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Add a transaction']"))).click()

    # Make sure move to the transaction page, table exits, and table only have 1 item.
    wait.until(EC.url_contains("/recording/new"))
    wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))
    wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "table tbody tr")) == 1)

    # Clicking on Record Sale leads to the sale history page to see result
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Record Sale']"))).click()
    wait.until(EC.url_contains("/sales/history"))

def test_record_sale_contain_many_product(logged_in):
    driver = logged_in
    open_page(logged_in, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[type='checkbox']"))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Add a transaction']"))).click()

    # Make sure move to the transaction page, table exits, and table only have 2 item.
    wait.until(EC.url_contains("/recording/new"))
    wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))
    wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "table tbody tr")) != 1)

    # Clicking on Record Sale leads to the sale history page to see result
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Record Sale']"))).click()
    wait.until(EC.url_contains("/sales/history"))

def test_subtotal_equal_total(logged_in):
    driver = logged_in
    open_page(logged_in, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "[type='checkbox']"))).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Add a transaction']"))).click()

    # Make sure move to the transaction page, table exits, and table only have 2 item.
    wait.until(EC.url_contains("/recording/new"))
    wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))

    transactionItems = driver.find_elements(By.CSS_SELECTOR, "table tbody tr")
    subtotal1 = transactionItems[0].find_elements(By.TAG_NAME, "td")[4]
    subtotal2 = transactionItems[1].find_elements(By.TAG_NAME, "td")[4]

    total = driver.find_elements(By.CSS_SELECTOR, "table tfoot tr td")[4]

    finalSubtotal = (to_number(subtotal1.text) + to_number(subtotal2.text)) / 100
    finalTotal = to_number(total.text) / 100
    assert finalTotal == finalSubtotal

def test_sale_exceed_stock_rejected(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")
    wait = WebDriverWait(driver, TIMEOUT)

    # Select the first product and save its stock as a number
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "table tbody input[type='checkbox']"))).click()
    row = driver.find_element(By.CSS_SELECTOR, "table tbody tr")
    stock = to_number(row.find_elements(By.TAG_NAME, "td")[4].text)

    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Add a transaction']"))).click()
    wait.until(EC.url_contains("/recording/new"))

    # Enter 1 more than the available stock
    quantity = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "table tbody tr td:nth-child(4) input")))
    quantity.send_keys(Keys.CONTROL, "a")
    quantity.send_keys(str(stock + 1))

    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Record Sale']"))).click()

    # The sale should be rejected
    wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "text-error")))
    assert "/sales/history" not in driver.current_url


# the function to test
# Reminder: pytest file::(function) -s

def test_function(logged_in):
    driver = logged_in
    open_page(driver, "/sales/recording")
    
    firstProduct = select_first_sale_product(driver)

    print("\n-------Console-------\n")
    print(firstProduct["sku"])