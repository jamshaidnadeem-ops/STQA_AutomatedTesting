"""
HomePage: Page Object for the Groovy Pakistan home page.
Verified locators from live DOM inspection on 2026-05-18.
"""
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class HomePage(BasePage):
    """
    Covers: logo visibility, announcement bar, nav menu, search icon click.
    All locators verified against the live Prestige theme DOM.
    """

    # --- VERIFIED LOCATORS ---
    # Logo: .logo__image-link is visible with height=24 ✓
    LOGO = (By.CSS_SELECTOR, "a.logo__image-link")

    # Announcement bar: [class*=announcement] returns text "NEW IN: LIVE IN PANTS" ✓
    ANNOUNCEMENT_BAR = (By.CSS_SELECTOR, "[class*='announcement-bar']")

    # Nav: .navlink--toplevel shows "SHOP", "THE FLASH SALE", "TRACK YOUR ORDER"
    NAV_ITEMS = (By.CSS_SELECTOR, ".navlink--toplevel")

    # Search: TWO summary elements exist — index [1] is visible (height:60)
    # We use JS click on ALL .search-popdown__toggle and pick the visible one
    SEARCH_TOGGLE = (By.CSS_SELECTOR, "summary.search-popdown__toggle")

    # Search input — present in DOM but only interactable after toggle click
    SEARCH_INPUT = (By.CSS_SELECTOR, "input.search-form__input")

    def open_site(self, url):
        """Navigate to the Groovy Pakistan website."""
        self.open_url(url)

    def is_logo_visible(self):
        """Check if the brand logo link is visible."""
        try:
            logo = self.wait_for_visibility(self.LOGO[0], self.LOGO[1])
            return logo.is_displayed()
        except Exception:
            return False

    def get_announcement_text(self):
        """Read text from the announcement bar ticker."""
        # Get all matching elements, return the first one with text
        els = self.driver.find_elements(*self.ANNOUNCEMENT_BAR)
        for el in els:
            t = el.text.strip()
            if t:
                return t
        return ""

    def get_nav_menu_texts(self):
        """Return list of visible top-level nav item texts."""
        time.sleep(1)  # Wait for nav to fully render
        els = self.driver.find_elements(*self.NAV_ITEMS)
        return [el.text.strip() for el in els if el.text.strip() and el.is_displayed()]

    def click_search(self):
        """
        Open the search popdown.
        Uses JS click on the VISIBLE search toggle (index 1 on desktop).
        """
        toggles = self.driver.find_elements(*self.SEARCH_TOGGLE)
        clicked = False
        for toggle in toggles:
            if toggle.size.get("width", 0) > 0 or toggle.size.get("height", 0) > 0:
                self.driver.execute_script("arguments[0].click();", toggle)
                clicked = True
                break
        if not clicked and toggles:
            # Fallback: JS click first one found
            self.driver.execute_script("arguments[0].click();", toggles[0])
        time.sleep(1.5)  # Wait for search bar animation

    def get_search_input(self):
        """Return the visible search input field after opening search."""
        inputs = self.driver.find_elements(*self.SEARCH_INPUT)
        for inp in inputs:
            if inp.size.get("width", 0) > 0:
                return inp
        # Fallback: return first
        return inputs[0] if inputs else None
