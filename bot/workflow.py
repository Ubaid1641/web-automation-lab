"""Core workflow: walk every listing page and extract every car — chaos or not.

Resilience rules baked into this module:
  1. After EVERY navigation we verify we are where we expect to be (URL path
     comparison). Detours are never silently accepted.
  2. Disruptions are cleared in a LOOP, not a single pass, because they chain
     (promo page -> captcha -> popup ...). This killed items before.
  3. If we end up somewhere unexpected with no known disruption on screen,
     we simply re-navigate to the target.
  4. Failed items are retried with a fresh navigation, and every lost item is
     reported honestly in the run summary.
"""
import json
import logging
from urllib.parse import urlparse

from playwright.sync_api import TimeoutError as PlaywrightTimeout

from bot import config, reporting
from bot.selectors import SELECTORS
from bot.handlers.blocked_click_handler import handle_blocked_clicks
from bot.handlers.captcha_handler import handle_captcha
from bot.handlers.cookie_handler import handle_cookie_banner
from bot.handlers.popup_handler import handle_popup
from bot.handlers.redirect_handler import handle_redirect
from bot.handlers.server_error_handler import retry_on_server_error

EXTRACT_TIMEOUT_MS = 8000     # sane explicit timeout — no more 30s dead waits
MAX_VISIT_ATTEMPTS = 3        # fresh-navigate retries per item
MAX_RECOVERY_ROUNDS = 8       # cap for the disruption-clearing loop


@retry_on_server_error
def safe_goto(page, url):
    """Navigate with domcontentloaded — never networkidle (it can hang)."""
    response = page.goto(url, wait_until="domcontentloaded", timeout=15000)
    if response is not None and response.status >= 500:
        raise Exception(f"Server error: HTTP {response.status}")


def same_page(page, expected_url):
    """True when the browser is on the expected page. Path compare only —
    query params like ?page= or ?verified= are noise."""
    return urlparse(page.url).path.rstrip("/") == urlparse(expected_url).path.rstrip("/")


def recover_to(page, expected_url):
    """Clear disruptions until the browser is back on expected_url."""
    for _ in range(MAX_RECOVERY_ROUNDS):
        handle_cookie_banner(page)
        handle_popup(page)
        handle_blocked_clicks(page)
        if handle_captcha(page):      # changes where we are -> re-check everything
            continue
        if handle_redirect(page):     # same
            continue
        if same_page(page, expected_url):
            return True
        reporting.event("DETOUR", f"On {page.url}, expected {expected_url} — re-navigating",
                        level=logging.WARNING)
        safe_goto(page, expected_url)
    return same_page(page, expected_url)


def extract_car_data(page):
    """Extract fields from a car detail page. Raises on missing elements."""
    title = page.locator(SELECTORS["car_title"]).first
    title.wait_for(state="visible", timeout=EXTRACT_TIMEOUT_MS)
    data = {"title": title.inner_text(timeout=2000).strip()}
    for field, selector_key in (("price", "car_price"), ("mileage", "car_mileage"),
                                ("condition", "car_condition"), ("description", "car_description")):
        data[field] = page.locator(SELECTORS[selector_key]).first.inner_text(timeout=2000).strip()
    return data


def visit_car(page, car_url):
    """Open one car page, survive whatever happens, return its data or None."""
    for attempt in range(1, MAX_VISIT_ATTEMPTS + 1):
        try:
            reporting.event("NAVIGATE", f"Opening {car_url} (attempt {attempt})")
            safe_goto(page, car_url)
            if not recover_to(page, car_url):
                raise RuntimeError(f"could not reach {car_url} after {MAX_RECOVERY_ROUNDS} recovery rounds")
            data = extract_car_data(page)
            data["url"] = car_url
            return data
        except Exception as exc:
            reporting.bump_retry("extraction")
            reporting.event("EXTRACT_FAIL",
                            f"Attempt {attempt}/{MAX_VISIT_ATTEMPTS} for {car_url}: {exc}",
                            level=logging.WARNING)
            reporting.screenshot(page, f"visit_fail_attempt{attempt}")
    return None


def goto_next_page(page, current_page_num):
    """Find the 'Next' button, extract its href, and navigate using safe_goto.
    
    We do NOT use .click() here because Playwright's click() does not return 
    the HTTP response object. If the server returns a 500 error on the next 
    page, .click() would silently load the error page, and the bot would see 
    '0 cars' and falsely assume the listing has ended.
    
    By extracting the href and using safe_goto(), the @retry_on_server_error 
    decorator will catch the 500 error and automatically retry.
    """
    next_btn = page.locator(SELECTORS["next_page_btn"])
    if next_btn.count() == 0 or not next_btn.is_visible():
        return False

    # Clear any obstructions (Scenario 8) before trying to read the button
    handle_blocked_clicks(page)

    href = next_btn.get_attribute("href")
    if not href:
        return False

    # Build the absolute URL
    next_url = href if href.startswith("http") else config.BASE_URL + href
    
    try:
        # safe_goto has the @retry_on_server_error decorator!
        # If the server throws a 500, this will automatically backoff and retry.
        safe_goto(page, next_url)
        return True
    except Exception as e:
        reporting.event("ERROR", f"Failed to reach next page after retries: {e}", level=logging.ERROR)
        reporting.screenshot(page, "pagination_failed")
        return False


def run_workflow(page, reporter=None):
    rep = reporter or reporting.get_reporter()
    rep.event("RUN_START", f"Workflow starting against {config.BASE_URL}")

    results = []
    seen_urls = []
    page_num = 1
    pages_visited = 0
    first_load_done = False

    while True:
        listing_url = f"{config.BASE_URL}/?page={page_num}"
        if not first_load_done:
            safe_goto(page, listing_url)
            first_load_done = True
        if not recover_to(page, listing_url):
            rep.screenshot(page, f"listing_unreachable_page{page_num}")
            raise RuntimeError(f"Listing page {page_num} is unreachable")
        pages_visited += 1

        links = page.locator(SELECTORS["car_link"]).all()
        rep.event("PAGE", f"Page {page_num}: {len(links)} cars listed")

        for link in links:
            href = link.get_attribute("href") or ""
            car_url = href if href.startswith("http") else config.BASE_URL + href
            if car_url not in seen_urls:
                seen_urls.append(car_url)

            item = visit_car(page, car_url)
            if item is not None:
                results.append(item)
                rep.event("EXTRACT_OK", f"Extracted: {item['title']}")
            else:
                rep.event("ITEM_LOST", f"Gave up on {car_url} after {MAX_VISIT_ATTEMPTS} attempts",
                          level=logging.ERROR)

            # Return to this exact listing page with a FRESH navigation —
            # deliberately not a Back click: it avoids stale-element problems.
            safe_goto(page, listing_url)
            recover_to(page, listing_url)

        if not goto_next_page(page, page_num):
            rep.event("PAGE", "No further pages — listing fully walked")
            break
        page_num += 1

    # ---- integrity check, persist artifacts, honest summary ----------------
    extracted_urls = {item["url"] for item in results}
    missing = [url for url in seen_urls if url not in extracted_urls]
    status = "PASS" if not missing else ("PARTIAL" if results else "FAIL")

    with open(rep.results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    summary = rep.write_summary(status, len(seen_urls), len(results), missing, pages_visited)
    _print_summary(summary)
    return results


def _print_summary(summary):
    lines = [
        "",
        "=" * 62,
        f" RUN SUMMARY {summary['run_id']}  —  {summary['status']}",
        "=" * 62,
        f" Duration      : {summary['duration_s']}s",
        f" Pages visited : {summary['pages_visited']}",
        f" Items         : {summary['items_extracted']}/{summary['items_expected']} extracted",
    ]
    if summary["missing_items"]:
        lines.append(f" Missing       : {summary['missing_items']}")
    if summary["disruptions"]:
        lines.append(" Disruptions   :")
        for name, count in sorted(summary["disruptions"].items()):
            lines.append(f"   - {name:<18} x{count}")
    else:
        lines.append(" Disruptions   : none")
    lines.append(f" Retries       : navigation={summary['retries']['navigation']}, "
                 f"extraction={summary['retries']['extraction']}")
    lines.append(f" Screenshots   : {len(summary['screenshots'])}")
    lines.append("=" * 62)
    logging.info("\n".join(lines))