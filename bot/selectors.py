SELECTORS = {
    # Scenario 2: cookie banner
    "cookie_banner": "#cookie-banner",
    "accept_cookies_btn": "#accept-cookies",
    # Scenario 1: newsletter popup
    "popup_overlay": "#newsletter-popup-overlay",
    "close_popup_btn": "#close-popup",
    # Scenario 3: captcha gate — math AND color challenges
    "captcha_page": "h2:has-text('Security Verification')",
    "captcha_math_input": "#captcha-answer",
    "captcha_submit": "#submit-captcha",
    "captcha_color_instruction": "#color-instruction",
    "captcha_color_box": ".color-box",
    "captcha_error": ".error",
    # Listing / pagination
    "car_card": ".car-card",
    "car_link": ".car-link",
    "next_page_btn": "#next-page",
    # Scenario 7: fallback chains for DOM drift
    "car_title": "#car-title, .alt-title",
    "car_price": "#car-price, .alt-price",
    "car_mileage": "#car-mileage, .alt-mileage",
    "car_condition": "#car-condition, .alt-condition",
    "car_description": "#car-description, .alt-description",
    "back_to_listings": "#back-to-listings, .alt-back, #return-home",
    # Scenario 6: redirect detection
    "promo_header": "h1:has-text('Special Promo!')",
    "proceed_link": "#proceed-to-car",
    # Scenario 8: blocked clicks
    "sticky_ad": "#sticky-ad",
    "close_sticky_ad": "#close-sticky-ad",
}