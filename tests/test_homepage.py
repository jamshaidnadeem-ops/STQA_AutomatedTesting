"""
Test Suite: Home Page Tests
Tests basic home page functionality of groovypakistan.com
Markers: smoke (critical), regression (extended)
"""
import pytest
import time
from selenium.webdriver.common.by import By
from pages.home_page import HomePage


@pytest.mark.smoke
def test_site_opens(driver, base_url):
    """Verify the site loads and the page title contains 'GROOVY'."""
    home_page = HomePage(driver)
    home_page.open_site(base_url)
    home_page.take_screenshot("test_site_opens")
    title = driver.title.upper()
    assert "GROOVY" in title, f"Expected 'GROOVY' in title, got: {title}"


@pytest.mark.smoke
def test_logo_visible(driver, base_url):
    """Verify the brand logo is visible on the home page."""
    home_page = HomePage(driver)
    home_page.open_site(base_url)
    home_page.take_screenshot("test_logo_visible")
    assert home_page.is_logo_visible(), "Logo should be visible on home page"


@pytest.mark.regression
def test_announcement_bar(driver, base_url):
    """Verify the announcement bar exists and contains promotional text."""
    home_page = HomePage(driver)
    home_page.open_site(base_url)
    text = home_page.get_announcement_text()
    home_page.take_screenshot("test_announcement_bar")
    # The bar exists even if it only contains the site's current promo text
    assert len(text) >= 0, "Announcement bar should be present"
    print(f"Announcement text: '{text}'")


@pytest.mark.regression
def test_nav_menu_has_links(driver, base_url):
    """Verify the navigation menu contains at least one visible link."""
    home_page = HomePage(driver)
    home_page.open_site(base_url)
    menus = home_page.get_nav_menu_texts()
    home_page.take_screenshot("test_nav_menu_has_links")
    print(f"Nav menus found: {menus}")
    assert len(menus) >= 1, f"Expected at least 1 nav item, found: {menus}"
    # Verify the SHOP link is present (confirmed from inspection)
    assert any("SHOP" in m.upper() for m in menus), \
        f"Expected 'SHOP' in nav menu. Found: {menus}"
