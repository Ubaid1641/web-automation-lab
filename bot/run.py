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
    ACCEPT_COOKIES,
    COOKIE_BANNER,
    CLOSE_POPUP,
    NEWSLETTER_POPUP_OVERLAY,
)
from bot.reporting import setup_logging, take_screenshot

# Ensure runs directory exists
RUNS_DIR = Path(__file__).parent.parent / "runs"
RUNS_DIR.mkdir(exist_ok=True)

BASE_URL = "http://localhost:5000"


def accept_cookies_if_present(page):
    """Accept cookies if the cookie banner is visible."""
    if page.is_visible(COOKIE_BANNER):
        page.click(ACCEPT_COOKIES)
        page.wait_for_selector(COOKIE_BANNER, state="hidden")


def close_popup_if_present(page):
    """Close newsletter popup if visible."""
    if page.is_visible(NEWSLETTER_POPUP_OVERLAY):
        page.click(CLOSE_POPUP)
        page.wait_for_selector(NEWSLETTER_POPUP_OVERLAY, state="hidden")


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
        page.goto(BASE_URL)
        page.wait_for_load_state("networkidle")

        # Handle initial popups
        accept_cookies_if_present(page)
        close_popup_if_present(page)

        # Take screenshot of initial page
        take_screenshot(page, "initial_page")

        page_num = 1
        while True:
            logger.info(f"Processing page {page_num}")

            # Get all car links on this page
            car_links = get_all_car_links(page)
            logger.info(f"Found {len(car_links)} cars on page {page_num}")

            # Visit each car detail page
            for link in car_links:
                page.goto(BASE_URL + link)
                page.wait_for_load_state("networkidle")
                page.wait_for_selector(CAR_TITLE)

                car_data = extract_car_data(page)
                car_data["url"] = BASE_URL + link
                cars.append(car_data)
                logger.info(f"Scraped: {car_data['title']}")

            # Check if there's a next page
            if has_next_page(page):
                go_to_next_page(page)
                page_num += 1
                # Handle any popups that might appear on new page
                accept_cookies_if_present(page)
                close_popup_if_present(page)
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
