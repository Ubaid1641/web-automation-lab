"""Bot entry point - scrapes car data from the sandbox site."""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from bot.selectors import (
    CAR_LINK,
    NEXT_PAGE,
    CAR_TITLE,
    CAR_PRICE,
    CAR_MILEAGE,
    CAR_CONDITION,
    CAR_DESCRIPTION,
)
from bot.reporting import setup_logging, take_screenshot
from bot.handlers.cookie_handler import handle_cookies
from bot.handlers.popup_handler import dismiss_popups
from bot.handlers.captcha_handler import handle_captcha
from bot.handlers.error_handler import retry_on_server_error

# Ensure runs directory exists
RUNS_DIR = Path(__file__).parent.parent / "runs"
RUNS_DIR.mkdir(exist_ok=True)

BASE_URL = "http://localhost:5000"


def extract_car_data(page):
    """Extract car details from the detail page."""
    return {
        "title": page.locator(CAR_TITLE).inner_text(),
        "price": page.locator(CAR_PRICE).inner_text(),
        "mileage": page.locator(CAR_MILEAGE).inner_text(),
        "condition": page.locator(CAR_CONDITION).inner_text(),
        "description": page.locator(CAR_DESCRIPTION).inner_text(),
    }


def get_all_car_links(page):
    """Get all car links from the current list page."""
    links = page.locator(CAR_LINK)
    count = links.count()
    car_links = []
    for i in range(count):
        href = links.nth(i).get_attribute("href")
        car_links.append(href)
    return car_links


def has_next_page(page):
    """Check if there is a next page available."""
    return page.is_visible(NEXT_PAGE)


def navigate_to_url(page, url):
    """Navigate to a URL with error handling."""
    page.goto(url)
    page.wait_for_load_state("networkidle")


def go_to_next_page(page):
    """Click the next page link."""
    page.click(NEXT_PAGE)
    page.wait_for_load_state("networkidle")


def run():
    """Main bot execution function."""
    logger = setup_logging()
    logger.info("Starting bot...")

    cars = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        # Navigate to the homepage
        logger.info(f"Navigating to {BASE_URL}")
        
        def _navigate():
            navigate_to_url(page, BASE_URL)
        
        retry_on_server_error(_navigate)
        
        # Handle cookies immediately after load
        handle_cookies(page)
        
        # Check for captcha after navigation
        handle_captcha(page)

        # Take screenshot of initial page
        take_screenshot(page, "initial_page")

        page_num = 1
        while True:
            logger.info(f"Processing page {page_num}")

            # Dismiss any popups before interacting
            dismiss_popups(page)

            # Get all car links on this page
            car_links = get_all_car_links(page)
            logger.info(f"Found {len(car_links)} cars on page {page_num}")

            # Visit each car detail page
            for link in car_links:
                def _visit_car():
                    page.goto(BASE_URL + link)
                    page.wait_for_load_state("networkidle")
                
                retry_on_server_error(_visit_car)
                
                # Check for captcha after navigation
                handle_captcha(page)
                
                # Dismiss popups on detail page
                dismiss_popups(page)
                
                page.wait_for_selector(CAR_TITLE)

                car_data = extract_car_data(page)
                car_data["url"] = BASE_URL + link
                cars.append(car_data)
                logger.info(f"Scraped: {car_data['title']}")

            # Check if there's a next page
            if has_next_page(page):
                # Dismiss popups before clicking next
                dismiss_popups(page)
                
                def _next_page():
                    go_to_next_page(page)
                
                retry_on_server_error(_next_page)
                
                # Check for captcha after navigation
                handle_captcha(page)
                
                page_num += 1
                # Handle any popups that might appear on new page
                dismiss_popups(page)
            else:
                logger.info("No more pages")
                break

        browser.close()

    # Save results to JSON
    output_file = RUNS_DIR / "cars.json"
    with open(output_file, "w") as f:
        json.dump(cars, f, indent=2)

    logger.info(f"Saved {len(cars)} cars to {output_file}")
    return cars


if __name__ == "__main__":
    run()
