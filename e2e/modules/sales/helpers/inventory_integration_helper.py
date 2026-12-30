from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from helper import open_page
from conftest import TIMEOUT

def restock(driver, sku, quantity):
    """Set a product's stock with the Adjust button on the inventory listing page."""
    wait = WebDriverWait(driver, TIMEOUT)
    open_page(driver, "/inventory/listing")

    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "input[placeholder='Search product']"))).send_keys(sku)
    wait.until(EC.element_to_be_clickable((By.XPATH, f"//tr[td[2][normalize-space()='{sku}']]//button[normalize-space()='Adjust']"))).click()

    # fill in the form
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Stock Correction']"))).click()
    driver.find_element(By.ID, "quantity").send_keys(str(quantity))
    driver.find_element(By.ID, "note").send_keys("Restock after e2e test")
    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "form button[type='submit']"))).click()

    # confirm, the form closes once the stock is saved
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Save']"))).click()
    wait.until(EC.invisibility_of_element_located((By.XPATH, "//h1[normalize-space()='Confirm Adjustment']")))