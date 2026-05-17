import os
import json
import time
from PIL import Image, ImageChops

class FailureAnalyzer:
    """
    Analyzes test failures by comparing screenshots and categorizing the root cause.
    """
    def __init__(self, log_path="reports/failure_log.json", baseline_dir="baselines"):
        self.log_path = log_path
        self.baseline_dir = baseline_dir
        if not os.path.exists("reports"):
            os.makedirs("reports")

    def analyze(self, test_name, exception, screenshot_path):
        category = "UNKNOWN"
        details = exception if isinstance(exception, str) else str(exception)
        
        # Check for timeout
        if "TimeoutException" in details or "timed out" in details.lower():
            category = "TIMEOUT"
        # Check for locator issues
        elif "NoSuchElementException" in details:
            category = "LOCATOR_BROKEN"
        # Check for network
        elif "net::ERR" in details or "connection" in details.lower():
            category = "NETWORK_ERROR"
        
        # UI Change Detection via Pixel Diff
        baseline_path = os.path.join(self.baseline_dir, f"{test_name}.png")
        if os.path.exists(baseline_path) and os.path.exists(screenshot_path):
            if self._is_ui_changed(baseline_path, screenshot_path):
                category = "UI_CHANGE"

        self._log_failure(test_name, category, details, screenshot_path)
        return category

    def _is_ui_changed(self, img1_path, img2_path):
        try:
            img1 = Image.open(img1_path).convert("RGB")
            img2 = Image.open(img2_path).convert("RGB")
            
            # Ensure same size
            if img1.size != img2.size:
                return True
                
            diff = ImageChops.difference(img1, img2)
            if diff.getbbox():
                # Some difference exists, calculate percentage
                # In a real framework, we'd use a threshold (e.g. > 1% pixels changed)
                return True
        except Exception as e:
            print(f"Error during pixel comparison: {e}")
        return False

    def _log_failure(self, test_name, category, details, screenshot):
        entry = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "test_name": test_name,
            "category": category,
            "details": details[:200],
            "screenshot": os.path.abspath(screenshot)
        }
        
        data = []
        if os.path.exists(self.log_path):
            with open(self.log_path, "r") as f:
                try:
                    data = json.load(f)
                except:
                    data = []
        
        data.append(entry)
        with open(self.log_path, "w") as f:
            json.dump(data, f, indent=4)
