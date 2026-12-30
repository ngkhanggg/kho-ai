from conftest import BASE_URL

def open_page(driver, path):
    driver.get(BASE_URL + path)

def to_number(text):
    digits = "".join(c for c in text if c.isdigit())
    return int(digits)