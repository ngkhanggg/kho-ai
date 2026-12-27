from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import open_page, to_number, TIMEOUT
from selenium.webdriver.common.keys import Keys

def test_record_sale_contain_single_product(logged_in):
    driver = logged_in
    open_page(logged_in, "/sales/recording")

    wait = WebDriverWait(driver, TIMEOUT)

    wait.until(EC.visibility_of_element_located((By.TAG_NAME, "table")))

    item1 = driver.find_element(By.CSS_SELECTOR, "table tbody tr")
    selectBox = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "table tbody input[type='checkbox']")))
    selectBox.click()

    currentStock = to_number(item1.find_elements(By.TAG_NAME, "td")[4].text)

    transactionButton = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Add a transaction']")))
    transactionButton.click()

    # Make sure move to the transaction page, table exits, and table only have 1 item.
    quantityEl = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "table tbody tr td:nth-child(4) input")))
    quantity = to_number(quantityEl.text)

    # Clicking on Record Sale leads to the sale history page to see result
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Record Sale']"))).click()
    open_page(logged_in, "/sales/recording")

    assert currentStock == currentStock - quantity
