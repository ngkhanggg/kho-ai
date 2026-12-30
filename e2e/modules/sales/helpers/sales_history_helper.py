import uuid
from decimal import Decimal
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from conftest import get_table_rows
from helper import open_page
from conftest import TIMEOUT


def to_price(text):
    """'1,250.50' -> Decimal('1250.50')"""
    return Decimal(text.replace(",", ""))


def get_sale_ids(driver):
    return [row[0] for row in get_table_rows(driver)]


def set_date_filter(driver, label, date):
    """label is "From: " or "To: ". Set by script, because typing a date depends on the computer's language."""
    dateEl = driver.find_element(By.CSS_SELECTOR, f"input[aria-label='{label}']")
    driver.execute_script("""
        const setValue = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
        setValue.call(arguments[0], arguments[1]);
        arguments[0].dispatchEvent(new Event('input', { bubbles: true }));
    """, dateEl, date.isoformat())


def sign_up_new_account(driver):
    """Create a new account and sign in, so the sales history is empty."""
    wait = WebDriverWait(driver, TIMEOUT)
    email = f"e2e-{uuid.uuid4().hex[:12]}@example.com"
    password = "E2e-Passw0rd!"

    open_page(driver, "/signup")
    wait.until(EC.visibility_of_element_located((By.ID, "form-fullname"))).send_keys("E2E Tester")
    driver.find_element(By.ID, "form-shopname").send_keys("E2E Shop")
    driver.find_element(By.ID, "form-email").send_keys(email)
    driver.find_element(By.ID, "form-password").send_keys(password)
    driver.find_element(By.ID, "form-confirm-password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    wait.until(EC.alert_is_present()).accept()

    wait.until(EC.url_contains("/signin"))
    wait.until(EC.visibility_of_element_located((By.ID, "form-email"))).send_keys(email)
    driver.find_element(By.ID, "form-password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    wait.until(EC.url_contains("/dashboard"))