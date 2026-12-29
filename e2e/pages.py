"""Page objects for the sales and inventory screens.

Selectors rely on aria-labels, button text and table headers that the app
already renders, so no test ids had to be added to the frontend.
"""
from decimal import Decimal

from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import BASE_URL

TIMEOUT = 15


def money(text: str) -> Decimal:
    """'1,250,000.00' / '75,000' / '25000' -> Decimal."""
    return Decimal(text.replace(",", "").strip())


class BasePage:
    def __init__(self, driver):
        self.d = driver
        self.wait = WebDriverWait(driver, TIMEOUT)

    def _xp(self, xpath):
        return self.wait.until(EC.visibility_of_element_located((By.XPATH, xpath)))

    def button(self, text):
        return self._xp(f"//button[normalize-space()='{text}']")

    def has_heading(self, text, timeout=TIMEOUT):
        try:
            WebDriverWait(self.d, timeout).until(
                EC.visibility_of_element_located((By.XPATH, f"//h2[normalize-space()='{text}']"))
            )
            return True
        except TimeoutException:
            return False

    def wait_table_loaded(self):
        # aria-busy is "true" while loading; the detail page omits it once loaded
        self.wait.until(
            lambda d: (
                d.find_elements(By.CSS_SELECTOR, "table")
                and not d.find_elements(By.CSS_SELECTOR, "table[aria-busy='true']")
            )
            or d.find_elements(By.XPATH, "//section//h2")
        )

    def table_rows(self):
        """Body rows as dicts keyed by header text."""
        self.wait_table_loaded()
        for _ in range(3):
            try:
                headers = [th.text.strip() for th in self.d.find_elements(By.CSS_SELECTOR, "table thead th")]
                rows = []
                for tr in self.d.find_elements(By.CSS_SELECTOR, "table tbody tr"):
                    cells = [td.text.strip() for td in tr.find_elements(By.TAG_NAME, "td")]
                    rows.append(dict(zip(headers, cells)))
                return rows
            except StaleElementReferenceException:
                continue
        raise AssertionError("table kept re-rendering")

    def set_react_input(self, element, value):
        """Set a controlled React input (date inputs can't be typed reliably)."""
        self.d.execute_script(
            """
            const [el, v] = arguments;
            const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
            setter.call(el, v);
            el.dispatchEvent(new Event('input', { bubbles: true }));
            """,
            element,
            value,
        )


class SalesRecordingPage(BasePage):
    def open(self):
        self.d.get(f"{BASE_URL}/sales/recording")
        self.wait_table_loaded()
        return self

    def product_names(self):
        return [r.get("Product") for r in self.table_rows()]

    def available_stock(self, name) -> int:
        row = next(r for r in self.table_rows() if r["Product"] == name)
        return int(row["Available Stock"])

    def select(self, *names):
        for n in names:
            box = self._xp(f"//input[@type='checkbox' and @aria-label='Select {n}']")
            if not box.is_selected():
                box.click()
        return self

    def add_transaction(self):
        self.button("Add a transaction").click()
        self.wait.until(EC.url_contains("/sales/recording/new"))
        return TransactionPage(self.d)


class TransactionPage(BasePage):
    def qty_input(self, name):
        return self._xp(f"//input[@aria-label='Quantity of {name}']")

    def set_quantity(self, name, value):
        el = self.qty_input(name)
        el.click()
        self.d.execute_script("arguments[0].select()", el)
        el.send_keys(str(value))
        return self

    def increase(self, name, times=1):
        for _ in range(times):
            self._xp(f"//button[@aria-label='Increase quantity of {name}']").click()
        return self

    def quantity(self, name) -> str:
        return self.qty_input(name).get_attribute("value")

    def line(self, name):
        row = self._xp(f"//tbody/tr[.//span[normalize-space()='{name}']]")
        cells = row.find_elements(By.TAG_NAME, "td")
        return {
            "sku": cells[1].text.strip(),
            "unit_price": money(cells[2].text),
            "subtotal": money(cells[4].text),
        }

    def total(self) -> Decimal:
        cells = self.d.find_elements(By.CSS_SELECTOR, "table tfoot td")
        assert cells[0].text.strip() == "Total sale amount"
        return money(cells[4].text)

    def record_button(self):
        return self._xp("//button[normalize-space()='Record Sale' or normalize-space()='Recording…']")

    def record_sale(self):
        self.record_button().click()
        return self

    def error_text(self) -> str:
        return self._xp("//p[@role='alert']").text


class SalesHistoryPage(BasePage):
    def open(self):
        self.d.get(f"{BASE_URL}/sales/history")
        self.wait_table_loaded()
        return self

    def rows(self):
        return self.table_rows()

    def ids(self):
        return [int(r["Transaction ID"]) for r in self.rows()]

    def _date_input(self, label):
        return self._xp(f"//input[@type='date' and @aria-label='{label}']")

    def set_from(self, yyyy_mm_dd):
        self.set_react_input(self._date_input("From: "), yyyy_mm_dd)
        return self

    def set_to(self, yyyy_mm_dd):
        self.set_react_input(self._date_input("To: "), yyyy_mm_dd)
        return self

    def from_value(self):
        return self._date_input("From: ").get_attribute("value")

    def wait_for_ids(self, expected):
        """Wait until the table (or empty state) shows exactly these sale ids."""
        def done(_):
            try:
                if not expected:
                    return self.d.find_elements(By.XPATH, "//section//h2")
                return not self.d.find_elements(By.CSS_SELECTOR, "table[aria-busy='true']") and self.ids() == expected
            except (StaleElementReferenceException, KeyError, ValueError):
                return False
        self.wait.until(done)

    def open_sale(self, sale_id):
        self._xp(f"//tbody/tr[td[1][normalize-space()='{sale_id}']]").click()
        self.wait.until(EC.url_contains(f"/sales/history/{sale_id}"))
        return SaleDetailPage(self.d)


class SaleDetailPage(BasePage):
    def open(self, sale_id):
        self.d.get(f"{BASE_URL}/sales/history/{sale_id}")
        return self

    def field(self, label):
        return self._xp(f"//dt[normalize-space()='{label}']/following-sibling::dd[1]").text

    def items(self):
        self._xp("//dt[normalize-space()='Transaction ID']")
        return self.table_rows()

    def total(self) -> Decimal:
        cells = self.d.find_elements(By.CSS_SELECTOR, "table tfoot td")
        return money(cells[-1].text)


class InventoryListingPage(BasePage):
    def open(self):
        self.d.get(f"{BASE_URL}/inventory/listing")
        self.wait_table_loaded()
        return self

    def stock_of(self, name) -> int:
        self._xp(f"//tbody/tr[.//span[normalize-space()='{name}']]")
        row = next(r for r in self.table_rows() if r["Product"] == name)
        return int(row["Stock Quantity"])


class InventoryHistoryPage(BasePage):
    def open(self):
        self.d.get(f"{BASE_URL}/inventory/history")
        self.wait_table_loaded()
        return self