"""
BasePage: Foundation for all Page Object classes.
Provides common actions with explicit waits and JavaScript fallbacks.
"""
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from core.self_healing import SelfHealingDriver


class BasePage:
    """
    Base class for all Page Objects.
    All page classes inherit from this to share common browser actions.
    Uses both explicit waits and JS-click fallbacks for reliability.
    """

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)
        self.sh_driver = SelfHealingDriver(driver)

    def open_url(self, url):
        """Navigate to a given URL and wait for page to load."""
        self.driver.get(url)
        time.sleep(2)  # Allow JS to settle

    def find_element(self, strategies, name="Element"):
        """
        Find element using self-healing multi-strategy approach.
        Tries each (By, value) strategy in order.
        """
        return self.sh_driver.find_element(strategies, name)

    def find_elements(self, by, value):
        """Find multiple elements with a single strategy."""
        return self.driver.find_elements(by, value)

    def safe_click(self, by, value, use_js=False):
        """
        Click an element safely. Uses JS click if standard click fails
        or if use_js=True is specified.
        """
        try:
            element = WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((by, value))
            )
            if use_js:
                self.driver.execute_script("arguments[0].click();", element)
            else:
                element.click()
            return element
        except Exception:
            # Fallback to JS click
            element = self.driver.find_element(by, value)
            self.driver.execute_script("arguments[0].click();", element)
            return element

    def safe_get_text(self, by, value, timeout=15):
        """
        Get text from an element. Uses presence (not visibility) check
        to handle elements that may be technically 'hidden' by CSS.
        """
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element.text.strip()
        except Exception:
            return ""

    def wait_for_presence(self, by, value, timeout=15):
        """Wait for element to be present in DOM (not necessarily visible)."""
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )

    def wait_for_visibility(self, by, value, timeout=15):
        """Wait for element to be visible."""
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located((by, value))
        )

    def click_by_strategies(self, strategies, name="Element"):
        """Click using a list of fallback strategies."""
        last_exc = None
        for by, value in strategies:
            try:
                el = WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((by, value))
                )
                self.driver.execute_script("arguments[0].click();", el)
                return el
            except Exception as e:
                last_exc = e
                continue
        raise Exception(f"Could not click {name} with any strategy. Last error: {last_exc}")

    def type_into(self, by, value, text):
        """Type text into an input field."""
        el = self.wait_for_presence(by, value)
        el.clear()
        el.send_keys(text)
        return el

    def take_screenshot(self, name):
        """Take a screenshot and save to screenshots/ folder."""
        import os
        os.makedirs("screenshots", exist_ok=True)
        path = f"screenshots/{name}_{time.strftime('%H-%M-%S')}.png"
        self.driver.save_screenshot(path)
        return path
