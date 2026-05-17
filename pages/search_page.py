"""
SearchPage: Page Object for the Search functionality on Groovy Pakistan.
Verified locators from live DOM inspection on 2026-05-18.
"""
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class SearchPage(BasePage):
    """
    Covers: typing a query, reading search results.
    The site uses a predictive search popdown; results appear in .card-wrapper.
    After pressing Enter it navigates to /search?q=...
    """

    # The search input — multiple exist, pick the one with non-zero width
    SEARCH_INPUT_CSS = "input.search-form__input"
    SEARCH_INPUT = (By.CSS_SELECTOR, "input.search-form__input")

    # After Enter, results appear as product-grid-item elements (verified from /search?q=cargo)
    RESULT_CARDS = (By.CSS_SELECTOR, ".product-grid-item, .grid__item")

    def get_search_input(self):
        """Return the active (visible/interactable) search input field."""
        time.sleep(1)
        inputs = self.driver.find_elements(*self.SEARCH_INPUT)
        # The visible one has width ~600; pick the largest
        best = None
        best_width = 0
        for inp in inputs:
            w = inp.size.get("width", 0)
            if w > best_width:
                best_width = w
                best = inp
        return best

    def type_search_query(self, query):
        """
        Type a query into the search input and press Enter.
        Navigates to the search results page.
        """
        inp = self.get_search_input()
        if inp is None:
            raise Exception("Search input not found")
        inp.clear()
        inp.send_keys(query)
        time.sleep(1)
        inp.send_keys(Keys.ENTER)
        time.sleep(3)

    def get_results_elements(self):
        """Return all product card elements on the search results page."""
        try:
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located(self.RESULT_CARDS)
            )
        except Exception:
            pass
        return self.driver.find_elements(*self.RESULT_CARDS)

    def is_search_input_visible(self):
        """Check if the search input is available and has non-zero size."""
        inp = self.get_search_input()
        return inp is not None and inp.size.get("width", 0) > 0
