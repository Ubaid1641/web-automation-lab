import logging
import json
from bot.config import BASE_URL
from bot.selectors import SELECTORS
from bot.handlers.cookie_handler import handle_cookie_banner
from bot.handlers.popup_handler import handle_popup
from bot.handlers.captcha_handler import handle_captcha
from bot.handlers.redirect_handler import handle_redirect
from bot.handlers.blocked_click_handler import handle_blocked_clicks
from bot.handlers.server_error_handler import retry_on_server_error
from bot.reporting import take_screenshot

def extract_car_data(page):
    return {
        "title": page.locator(SELECTORS["car_title"]).inner_text(),
        "price": page.locator(SELECTORS["car_price"]).inner_text(),
        "mileage": page.locator(SELECTORS["car_mileage"]).inner_text(),
        "condition": page.locator(SELECTORS["car_condition"]).inner_text(),
        "description": page.locator(SELECTORS["car_description"]).inner_text()
    }

@retry_on_server_error
def safe_goto(page, url):
    response = page.goto(url, wait_until="domcontentloaded", timeout=15000)
    if response and response.status >= 500:
        raise Exception(f"Server error: HTTP {response.status}")
    # FIX: Use domcontentloaded instead of networkidle to prevent hanging
    # networkidle waits for ALL network activity to stop, which can hang with popups
    page.wait_for_load_state("domcontentloaded", timeout=10000)

def run_workflow(page):
    logging.info("Starting workflow...")
    extracted_data = []
    current_page_num = 1
    
    safe_goto(page, f"{BASE_URL}?page={current_page_num}")
    handle_cookie_banner(page)
    handle_popup(page)
    
    while True:
        handle_popup(page)
        handle_blocked_clicks(page) # Clear obstructions before interacting
        
        car_links = page.locator(SELECTORS["car_link"]).all()
        logging.info(f"Found {len(car_links)} cars on page {current_page_num}.")
        
        for link in car_links:
            car_url = link.get_attribute("href")
            full_url = BASE_URL + car_url if not car_url.startswith("http") else car_url
            
            safe_goto(page, full_url)
            
            # Handle interceptions in order of likelihood
            handle_captcha(page)
            handle_redirect(page)
            handle_popup(page)
                
            try:
                data = extract_car_data(page)
                data["url"] = full_url
                extracted_data.append(data)
                logging.info(f"Extracted: {data['title']}")
            except Exception as e:
                logging.error(f"Failed to extract data from {full_url}: {e}")
                take_screenshot(page, "extract_error")
                
            safe_goto(page, f"{BASE_URL}?page={current_page_num}")
            handle_cookie_banner(page)
            handle_popup(page)
            
        next_btn = page.locator(SELECTORS["next_page_btn"])
        if next_btn.is_visible():
            current_page_num += 1
            safe_goto(page, f"{BASE_URL}?page={current_page_num}")
            handle_cookie_banner(page)
            handle_popup(page)
        else:
            logging.info("No more pages. Workflow complete.")
            break
            
    with open("runs/results.json", "w") as f:
        json.dump(extracted_data, f, indent=2)
    logging.info(f"Saved {len(extracted_data)} items to runs/results.json")
    return extracted_data