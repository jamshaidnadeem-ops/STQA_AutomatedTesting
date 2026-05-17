"""
ProductPage: Page Object for individual product pages on Groovy Pakistan.
Verified locators from live DOM inspection on 2026-05-18.
Live URL tested: /collections/cargos/products/the-tactical-cargo-camo
"""
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class ProductPage(BasePage):
    """
    Covers: product title, price, size selection, add-to-cart.
    Self-healing locators used for Add to Cart and Size buttons.
    """

    # --- VERIFIED LOCATORS ---
    # Title: h1.product__title, Text: 'The Tactical Cargo | Camo' ✓
    PRODUCT_TITLE = (By.CSS_SELECTOR, "h1.product__title")

    # Price: .product__price [data-product-price], Text: 'Rs.3,999.00' ✓
    PRODUCT_PRICE = (By.CSS_SELECTOR, "[data-product-price]")

    # Add to Cart: button.product__submit__add, Text: 'ADD TO CART' ✓
    ADD_TO_CART = (By.CSS_SELECTOR, "button.product__submit__add")

    # Size dropdown toggle: .select-popout__toggle ✓
    SIZE_TOGGLE = (By.CSS_SELECTOR, "button.select-popout__toggle")

    # Size options that appear after clicking the toggle
    SIZE_OPTIONS = (By.CSS_SELECTOR, ".select-popout__option, [class*='select-popout__option']")

    # Self-healing fallback strategies for Add to Cart (required per spec)
    ADD_TO_CART_STRATEGIES = [
        (By.CSS_SELECTOR, "button.product__submit__add"),
        (By.NAME, "add"),
        (By.XPATH, "//button[contains(text(),'ADD TO CART') or contains(text(),'Add to Cart')]"),
        (By.CSS_SELECTOR, "[data-add-to-cart]"),
    ]

    # Self-healing fallback strategies for size options (required per spec)
    SIZE_STRATEGIES = [
        (By.CSS_SELECTOR, ".select-popout__option"),
        (By.CSS_SELECTOR, "[class*='popout__option']"),
        (By.XPATH, "//button[contains(@class,'select-popout__option')]"),
    ]

    def get_product_title(self):
        """Read the product's h1 title."""
        return self.safe_get_text(*self.PRODUCT_TITLE)

    def get_product_price(self):
        """Read the product price using data attribute."""
        # Try [data-product-price] first, fall back to .product__price
        els = self.driver.find_elements(*self.PRODUCT_PRICE)
        for el in els:
            if el.text.strip():
                return el.text.strip()
        return self.safe_get_text(By.CSS_SELECTOR, ".product__price")

    def get_size_options(self):
        """
        Return list of available size option elements.
        Clicks the dropdown toggle first if options are not visible.
        Uses self-healing strategies (required per spec).
        """
        # First check if options are already visible
        options = self.driver.find_elements(*self.SIZE_OPTIONS)
        visible_options = [o for o in options if o.is_displayed()]

        if not visible_options:
            # Click the size dropdown toggle
            toggles = self.driver.find_elements(*self.SIZE_TOGGLE)
            for t in toggles:
                if t.is_displayed():
                    t.click()
                    time.sleep(1)
                    break

        # Use self-healing to find options
        try:
            return self.find_element(self.SIZE_STRATEGIES, "Size Options")
        except Exception:
            return self.driver.find_elements(*self.SIZE_OPTIONS)

    def select_size(self, size_text="L"):
        """
        Select a size from the dropdown. Uses self-healing locator.
        Falls back to first available size if requested size not found.
        """
        # Open dropdown
        toggles = self.driver.find_elements(*self.SIZE_TOGGLE)
        for t in toggles:
            if t.is_displayed():
                t.click()
                time.sleep(1)
                break

        # Find and click matching size
        options = self.driver.find_elements(*self.SIZE_OPTIONS)
        for option in options:
            if size_text.upper() in option.text.upper():
                self.driver.execute_script("arguments[0].click();", option)
                time.sleep(0.5)
                return True

        # Fallback: click first available option
        if options:
            print(f"INFO: Size '{size_text}' not found, selecting first: '{options[0].text}'")
            self.driver.execute_script("arguments[0].click();", options[0])
            return True

        return False

    def click_add_to_cart(self):
        """
        Click the Add to Cart button.
        Uses self-healing multi-strategy locator (required per spec).
        """
        # Use self-healing driver
        el = self.find_element(self.ADD_TO_CART_STRATEGIES, "Add to Cart Button")
        self.driver.execute_script("arguments[0].click();", el)
        time.sleep(3)  # Wait for cart drawer animation

    def is_add_to_cart_displayed(self):
        """Check if the Add to Cart button is visible."""
        els = self.driver.find_elements(*self.ADD_TO_CART)
        return any(e.is_displayed() for e in els)
