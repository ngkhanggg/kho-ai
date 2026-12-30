from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException

from helper import to_number
from conftest import TIMEOUT

def get_sales_buttons(driver):
    wait = WebDriverWait(driver, TIMEOUT, ignored_exceptions=[StaleElementReferenceException])

    searchBox = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input[placeholder='Search product']")))
    addTransBtn = wait.until(EC.visibility_of_element_located((By.XPATH, "//button[normalize-space()='Add a transaction']")))
    selectAllProductTick = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input[aria-label='Select all products']")))

    return searchBox, addTransBtn, selectAllProductTick

def select_first_sale_product(driver):
    wait = WebDriverWait(driver, TIMEOUT, ignored_exceptions=[StaleElementReferenceException])

    # Wait until product exist
    wait.until(lambda d: d.find_element(By.CSS_SELECTOR, "table tbody tr").text.strip())

    firstProductEl = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR,"table tbody tr")))
    cells = firstProductEl.find_elements(By.TAG_NAME, "td")

    return {
        "tickBox": cells[0].find_element(By.TAG_NAME, "input"),
        "name": cells[1].text.strip(),
        "sku": cells[2].text.strip(),
        "price": to_number(cells[3].text),
        "stock": to_number(cells[4].text),
    }

def select_many_sale_product(driver):
    wait = WebDriverWait(driver, TIMEOUT, ignored_exceptions=[StaleElementReferenceException])

    # Wait until product exist
    wait.until(lambda d: d.find_element(By.CSS_SELECTOR, "table tbody tr").text.strip())

    productListEl = wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, "table tbody tr"))

    productList = []

    for product in productListEl:
        cells = product.find_elements(By.TAG_NAME, "td")

        productList.append({
            "tickBox": cells[0].find_element(By.TAG_NAME, "input"),
            "name": cells[1].text.strip(),
            "sku": cells[2].text.strip(),
            "price": to_number(cells[3].text),
            "stock": to_number(cells[4].text),
        })
    return productList