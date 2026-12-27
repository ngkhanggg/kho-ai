import os
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import time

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