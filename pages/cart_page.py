"""
CartPage: Page Object for cart management on Groovy Pakistan.
The site uses a slide-in cart DRAWER, not a separate /cart page.
The /cart page only shows an h1 with "Cart" — item details are in the drawer.
Verified from live DOM inspection on 2026-05-18.
"""
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class CartPage(BasePage):
    """
    Covers: opening cart drawer, reading items, removing items, empty cart state.
    Self-healing locators used for Remove button and Cart Items (required per spec).
    """

    # --- VERIFIED LOCATORS ---
    # Cart toggle - the visible one has width=63 ✓
    CART_TOGGLE = (By.CSS_SELECTOR, ".cart__toggle")

    # Cart drawer that slides in from the right
    CART_DRAWER = (By.CSS_SELECTOR, ".cart-drawer, [class*='cart-drawer']")

    # Items inside the cart drawer
    CART_ITEM = (By.CSS_SELECTOR, ".cart-drawer__item, [class*='cart-drawer__item']")
    CART_ITEM_TITLE = (By.CSS_SELECTOR, ".cart-drawer__item__title, [class*='cart-drawer__item'] a")

    # Remove button - self-healing strategies (required per spec)
    REMOVE_STRATEGIES = [
        (By.CSS_SELECTOR, ".cart-drawer__item__remove"),
        (By.CSS_SELECTOR, "[class*='cart-drawer__item__remove']"),
        (By.XPATH, "//a[contains(@class,'remove') and contains(@href,'change')]"),
        (By.CSS_SELECTOR, ".cart-item__remove"),
        (By.XPATH, "//a[contains(@aria-label,'Remove')]"),
    ]

    # Cart item strategies for self-healing (required per spec)
    CART_ITEM_STRATEGIES = [
        (By.CSS_SELECTOR, ".cart-drawer__item"),
        (By.CSS_SELECTOR, "[class*='cart-drawer__item']"),
        (By.CSS_SELECTOR, ".cart-item"),
        (By.XPATH, "//div[contains(@class,'cart') and contains(@class,'item')]"),
    ]

    # Empty cart - on /cart page, it's just h1 text "Cart" with no line items
    # In the drawer, empty state shows a message
    EMPTY_CART_MSG = (By.CSS_SELECTOR, "[class*='cart-empty'], [class*='cart__empty'], .cart-drawer__body p")

    def open_cart_drawer(self):
        """
        Click the cart toggle to open the sliding cart drawer.
        Picks the visible cart toggle (has non-zero size).
        """
        toggles = self.driver.find_elements(*self.CART_TOGGLE)
        for toggle in toggles:
            if toggle.is_displayed() and toggle.size.get("width", 0) > 0:
                self.driver.execute_script("arguments[0].click();", toggle)
                time.sleep(2)  # Wait for drawer animation
                return
        # Fallback - click first one
        if toggles:
            self.driver.execute_script("arguments[0].click();", toggles[0])
            time.sleep(2)

    def get_cart_item_names(self):
        """
        Return list of product names in the cart drawer.
        Uses self-healing strategies (required per spec).
        """
        time.sleep(1)
        # Try drawer item titles first
        items = self.driver.find_elements(*self.CART_ITEM_TITLE)
        names = [i.text.strip() for i in items if i.text.strip()]
        if names:
            return names

        # Self-healing fallback
        try:
            el = self.find_element(self.CART_ITEM_STRATEGIES, "Cart Items")
            return [el.text.strip()] if el.text.strip() else []
        except Exception:
            return []

    def get_cart_item_count(self):
        """Return how many items are in the cart drawer."""
        items = self.driver.find_elements(*self.CART_ITEM)
        return len([i for i in items if i.is_displayed()])

    def remove_first_item(self):
        """
        Remove the first item from the cart.
        Uses self-healing multi-strategy locator (required per spec).
        """
        try:
            remove_btn = self.find_element(self.REMOVE_STRATEGIES, "Remove Button")
            self.driver.execute_script("arguments[0].click();", remove_btn)
            time.sleep(2)
        except Exception as e:
            print(f"WARNING: Could not click remove button: {e}")

    def is_cart_empty(self):
        """
        Check if the cart is empty.
        Works both on /cart page and in the drawer.
        """
        # Method 1: Check /cart page for zero line items
        if "/cart" in self.driver.current_url:
            items = self.driver.find_elements(By.CSS_SELECTOR, ".cart-item, .cart__item")
            if not items:
                return True

        # Method 2: Check for empty state message in drawer
        msgs = self.driver.find_elements(*self.EMPTY_CART_MSG)
        for msg in msgs:
            if msg.is_displayed() and msg.text.strip():
                return True

        # Method 3: Check cart count indicator = 0
        count_els = self.driver.find_elements(By.CSS_SELECTOR, ".cart-indicator, .cart-count-bubble span")
        for el in count_els:
            if el.text.strip() in ["0", ""]:
                return True

        return False

    def get_empty_cart_text(self):
        """Get the text shown when cart is empty."""
        msgs = self.driver.find_elements(*self.EMPTY_CART_MSG)
        for msg in msgs:
            if msg.text.strip():
                return msg.text.strip()
        return ""
