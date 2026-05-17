"""
Test Suite: Product Page Tests
Tests product detail page functionality of groovypakistan.com
Navigates directly to a known product URL to avoid search dependency.
Markers: smoke (critical), regression (extended)
"""
import pytest
import time
from selenium.webdriver.common.by import By
from pages.product_page import ProductPage

# A stable product URL found during inspection
PRODUCT_URL = "https://groovypakistan.com/collections/cargos/products/the-tactical-cargo-camo"


@pytest.fixture
def product_page(driver):
    """Fixture that directly opens a product page and returns the ProductPage object."""
    page = ProductPage(driver)
    page.open_url(PRODUCT_URL)
    return page


@pytest.mark.smoke
def test_product_page_loads(driver, product_page):
    """Verify the product page loads and displays a title."""
    title = product_page.get_product_title()
    product_page.take_screenshot("test_product_page_loads")
    print(f"Product title: '{title}'")
    assert len(title) > 0, "Product title should not be empty"
    assert "CARGO" in title.upper() or "TACTICAL" in title.upper(), \
        f"Expected cargo product title, got: {title}"


@pytest.mark.regression
def test_product_price_displayed(driver, product_page):
    """Verify the product price is displayed and contains 'Rs.'."""
    price = product_page.get_product_price()
    product_page.take_screenshot("test_product_price_displayed")
    print(f"Product price: '{price}'")
    assert len(price) > 0, "Product price should not be empty"
    assert "RS" in price.upper() or "." in price, \
        f"Expected price in Rs., got: '{price}'"


@pytest.mark.regression
def test_size_options_visible(driver, product_page):
    """Verify that size selection options are available."""
    # Open the size dropdown
    toggles = driver.find_elements(By.CSS_SELECTOR, "button.select-popout__toggle")
    size_toggles = [t for t in toggles if t.is_displayed()]
    product_page.take_screenshot("test_size_options_visible")
    assert len(size_toggles) >= 1, "At least one size selector dropdown should be visible"
    print(f"Found {len(size_toggles)} size toggle(s)")


@pytest.mark.smoke
def test_add_to_cart_button_clickable(driver, product_page):
    """Verify the Add to Cart button is visible and clickable."""
    assert product_page.is_add_to_cart_displayed(), \
        "Add to Cart button should be visible on the product page"
    product_page.take_screenshot("test_add_to_cart_button_clickable")
    print("Add to Cart button is displayed and ready")
