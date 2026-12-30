import os
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import StaleElementReferenceException


BASE_URL = "http://localhost:5173"

# Show the window || note: False = show
HEADLESS = False

# Seconds before timeout
TIMEOUT = 5

TESTACCOUNT = {
    "email": "demo@example.com",
    "password": "KhoAI-Demo-2026!",
}

@pytest.fixture(scope="session")
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()

@pytest.fixture(scope="session") 
def logged_in(driver):
    wait = WebDriverWait(driver, TIMEOUT)
    driver.get(f"{BASE_URL}/signin")
    
    # Wait until Login page's input load then fill in data and click button
    wait.until(EC.visibility_of_element_located((By.ID, "form-email"))).send_keys(TESTACCOUNT["email"])
    wait.until(EC.visibility_of_element_located((By.ID, "form-password"))).send_keys(TESTACCOUNT["password"])
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "button[type='submit']"))).click()

    wait.until(EC.url_contains("/dashboard"))
    return driver

def open_page(driver, path):
    driver.get(BASE_URL + path)


def to_number(text):
    digits = "".join(c for c in text if c.isdigit())
    return int(digits)

def select_first_sale_product(driver):
    wait = WebDriverWait(driver, TIMEOUT)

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

def get_table_rows(driver):
    """Return the text of every table row, or [] when the page shows its empty message."""
    wait = WebDriverWait(driver, TIMEOUT, ignored_exceptions=[StaleElementReferenceException])

    # The table is "busy" when loading
    wait.until(lambda d: not d.find_elements(By.CSS_SELECTOR, "table[aria-busy='true']")
               and d.find_elements(By.CSS_SELECTOR, "table, section h2"))

    def read_rows(d):
        rows = d.find_elements(By.CSS_SELECTOR, "table tbody tr")
        return {"rows": [[cell.text.strip() for cell in row.find_elements(By.TAG_NAME, "td")] for row in rows]}

    return wait.until(read_rows)["rows"]


def record_sale(driver, quantity):
    """On the transaction page: set the first item's quantity, then click Record Sale."""
    wait = WebDriverWait(driver, TIMEOUT)

    quantityEl = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "table tbody input[type='number']")))
    driver.execute_script("arguments[0].select()", quantityEl)
    quantityEl.send_keys(str(quantity))
    assert quantityEl.get_attribute("value") == str(quantity)

    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Record Sale']"))).click()


def get_stock(driver, sku):
    """Read a product's stock on the inventory listing page."""
    wait = WebDriverWait(driver, TIMEOUT)
    open_page(driver, "/inventory/listing")

    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input[placeholder='Search product']"))).send_keys(sku)
    row = next(row for row in get_table_rows(driver) if row[1] == sku)
    return to_number(row[3])


def get_newest_adjustment(driver, sku):
    """Read a product's newest row on the inventory history page (newest rows come first)."""
    open_page(driver, "/inventory/history")
    row = next(row for row in get_table_rows(driver) if row[1] == sku)
    return {"type": row[2], "previous": int(row[3]), "changed": int(row[4]), "current": int(row[5])}


def open_newest_sale(driver):
    """Open the newest sale from the sales history page and return its transaction ID."""
    wait = WebDriverWait(driver, TIMEOUT)
    open_page(driver, "/sales/history")

    saleId = get_table_rows(driver)[0][0]
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "table tbody tr"))).click()
    wait.until(EC.url_contains(f"/sales/history/{saleId}"))
    wait.until(EC.visibility_of_element_located((By.XPATH, f"//dd[normalize-space()='{saleId}']")))
    return saleId