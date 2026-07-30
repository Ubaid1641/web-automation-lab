def go_back_to_listings(page):
    """Go back to listings page, handle popups."""
    dismiss_popups(page)
    page.wait_for_selector(BACK_TO_LISTINGS)
    page.click(BACK_TO_LISTINGS)
    page.wait_for_load_state("domcontentloaded")
    _validate_page_response(page, None, CAR_LIST)
    handle_captcha(page)
    page.wait_for_selector(CAR_LIST)