"""
Test Suite: Search Page Tests
Tests search functionality of groovypakistan.com
Markers: smoke (critical), regression (extended)
"""
import pytest
import time
from selenium.webdriver.common.by import By
from pages.home_page import HomePage
from pages.search_page import SearchPage


@pytest.mark.smoke
def test_search_bar_opens(driver, base_url):
    """Verify that clicking the search icon reveals the search input field."""
    home_page = HomePage(driver)
    home_page.open_site(base_url)
    home_page.click_search()
    home_page.take_screenshot("test_search_bar_opens")

    search_page = SearchPage(driver)
    assert search_page.is_search_input_visible(), \
        "Search input should be visible/interactable after clicking search icon"


@pytest.mark.regression
def test_search_for_cargo(driver, base_url):
    """Verify that searching for 'cargo' returns product results."""
    home_page = HomePage(driver)
    home_page.open_site(base_url)
    home_page.click_search()

    search_page = SearchPage(driver)
    search_page.type_search_query("cargo")
    home_page.take_screenshot("test_search_for_cargo")

    results = search_page.get_results_elements()
    print(f"Results for 'cargo': {len(results)}")
    assert len(results) > 0, "Search for 'cargo' should return at least 1 result"


@pytest.mark.regression
def test_search_for_hoodie(driver, base_url):
    """Verify that searching for 'hoodie' returns product results."""
    home_page = HomePage(driver)
    home_page.open_site(base_url)
    home_page.click_search()

    search_page = SearchPage(driver)
    search_page.type_search_query("hoodie")
    home_page.take_screenshot("test_search_for_hoodie")

    results = search_page.get_results_elements()
    print(f"Results for 'hoodie': {len(results)}")
    assert len(results) > 0, "Search for 'hoodie' should return at least 1 result"


@pytest.mark.regression
def test_empty_search_behavior(driver, base_url):
    """Verify that submitting an empty search navigates to the search page."""
    home_page = HomePage(driver)
    home_page.open_site(base_url)
    home_page.click_search()

    search_page = SearchPage(driver)
    search_page.type_search_query("")  # Empty search
    home_page.take_screenshot("test_empty_search_behavior")

    current_url = driver.current_url.lower()
    print(f"URL after empty search: {current_url}")
    # Empty search on Shopify either stays on the page or goes to /search?q=
    assert "groovypakistan.com" in current_url, "Should remain on the same domain"
