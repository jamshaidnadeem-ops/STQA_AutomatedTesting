import json
import os
import difflib
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, TimeoutException

class SelfHealingDriver:
    """
    A wrapper for Selenium WebDriver that provides self-healing capabilities.
    If a locator fails, it tries fallback strategies and similarity scoring.
    """
    def __init__(self, driver, log_path="reports/healed_locators.json"):
        self.driver = driver
        self.log_path = log_path
        if not os.path.exists("reports"):
            os.makedirs("reports")

    def find_element(self, strategies, original_name="Unknown"):
        """
        strategies: List of tuples (By.TYPE, "value")
        """
        for by, value in strategies:
            try:
                element = self.driver.find_element(by, value)
                if element.is_displayed():
                    return element
            except NoSuchElementException:
                continue

        # If all strategies fail, attempt self-healing via similarity
        return self._heal(strategies, original_name)

    def _heal(self, strategies, original_name):
        print(f"DEBUG: Attempting self-healing for {original_name}...")
        
        # Simple heuristic: scan all interactive elements and find best text match
        # In a real-world scenario, we'd look at more attributes (class, id, etc.)
        candidates = self.driver.find_elements(By.XPATH, "//*[self::button or self::a or self::input or self::span]")
        
        target_value = strategies[0][1] # Use the first strategy's value as target for healing
        best_match = None
        highest_score = 0
        
        for candidate in candidates:
            try:
                # Compare text, ID, or class name
                text = candidate.text or ""
                cid = candidate.get_attribute("id") or ""
                cclass = candidate.get_attribute("class") or ""
                
                score = max(
                    difflib.SequenceMatcher(None, target_value, text).ratio(),
                    difflib.SequenceMatcher(None, target_value, cid).ratio(),
                    difflib.SequenceMatcher(None, target_value, cclass).ratio()
                )
                
                if score > highest_score:
                    highest_score = score
                    best_match = candidate
            except:
                continue

        if best_match and highest_score > 0.6:
            self._log_healed(original_name, strategies[0], best_match)
            return best_match
        
        raise NoSuchElementException(f"Could not find or heal element: {original_name}")

    def _log_healed(self, name, original, healed_element):
        log_entry = {
            "element_name": name,
            "original_locator": str(original),
            "healed_tag": healed_element.tag_name,
            "healed_text": healed_element.text[:50],
            "confidence": "High"
        }
        
        data = []
        if os.path.exists(self.log_path):
            with open(self.log_path, "r") as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError:
                    data = []
        
        data.append(log_entry)
        with open(self.log_path, "w") as f:
            json.dump(data, f, indent=4)
        print(f"HEALED: Successfully healed locator for {name}")
