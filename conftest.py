"""
conftest.py — Pytest configuration for the SQTA Framework.
Provides: browser driver fixture, base_url, screenshot on failure, markers.
Logs ALL test results (pass + fail) to reports/test_results.json for the dashboard.
"""
import pytest
import os
import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from core.failure_analyzer import FailureAnalyzer

RESULTS_LOG = "reports/test_results.json"


def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        action="store",
        default="false",
        help="Run Chrome in headless mode: true or false"
    )


def pytest_configure(config):
    config.addinivalue_line("markers", "smoke: marks tests as smoke/critical tests")
    config.addinivalue_line("markers", "regression: marks tests as regression tests")
    # Clear results log at the start of each run
    os.makedirs("reports", exist_ok=True)
    with open(RESULTS_LOG, "w") as f:
        json.dump([], f)


@pytest.fixture(scope="session")
def base_url():
    return "https://groovypakistan.com"


@pytest.fixture
def driver(request):
    chrome_options = Options()
    headless = request.config.getoption("--headless", default="false")
    if headless.lower() == "true":
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.maximize_window()
    yield driver
    driver.quit()


def _get_module_name(item):
    """Extract a clean module name from the test item."""
    parts = item.nodeid.split("::")
    if parts:
        filename = parts[0].replace("tests/", "").replace("tests\\", "").replace(".py", "")
        return filename.replace("test_", "").title()
    return "Unknown"


def _get_marker(item):
    """Get the test marker (smoke/regression)."""
    for marker in item.iter_markers():
        if marker.name in ("smoke", "regression"):
            return marker.name
    return "general"


def _append_result(entry):
    """Append a test result entry to the JSON log."""
    data = []
    if os.path.exists(RESULTS_LOG):
        with open(RESULTS_LOG, "r") as f:
            try:
                data = json.load(f)
            except Exception:
                data = []
    data.append(entry)
    with open(RESULTS_LOG, "w") as f:
        json.dump(data, f, indent=2)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Runs after each test phase. Logs result to JSON and saves screenshot on failure.
    """
    outcome = yield
    rep = outcome.get_result()

    if rep.when != "call":
        return

    status = "PASSED" if not rep.failed else "FAILED"
    screenshot_path = ""
    failure_category = ""
    error_msg = ""

    if rep.failed:
        try:
            driver = item.funcargs.get("driver")
            if driver:
                os.makedirs("screenshots", exist_ok=True)
                timestamp = time.strftime("%H-%M-%S")
                screenshot_path = f"screenshots/FAIL_{item.name}_{timestamp}.png"
                driver.save_screenshot(screenshot_path)
                print(f"\n[SCREENSHOT] Saved: {screenshot_path}")

                error_msg = str(rep.longrepr)[:300] if rep.longrepr else ""
                analyzer = FailureAnalyzer()
                failure_category = analyzer.analyze(
                    test_name=item.name,
                    exception=error_msg,
                    screenshot_path=screenshot_path
                )
                print(f"[FAILURE] {item.name}: {failure_category}")
        except Exception as e:
            print(f"\n[WARNING] Could not capture screenshot: {e}")

    entry = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "test_name": item.name,
        "module": _get_module_name(item),
        "marker": _get_marker(item),
        "status": status,
        "duration": round(rep.duration, 2) if hasattr(rep, "duration") else 0,
        "screenshot": screenshot_path,
        "failure_category": failure_category,
        "error": error_msg[:200] if error_msg else ""
    }
    _append_result(entry)
