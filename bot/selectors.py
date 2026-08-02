SELECTORS = {
    "cookie_banner": "#cookie-banner",
    "accept_cookies_btn": "#accept-cookies",
    
    "popup_overlay": "#newsletter-popup-overlay",
    "close_popup_btn": "#close-popup",
    
    "captcha_page": "h2:has-text('Security Verification')",
    "captcha_input": "#captcha-answer",
    "captcha_submit": "#submit-captcha",
    
    "car_card": ".car-card",
    "car_link": ".car-link",
    "next_page_btn": "#next-page",
    
    # SCENARIO 7: Fallback chains for DOM Drift
    "car_title": "#car-title, .alt-title",
    "car_price": "#car-price, .alt-price",
    "car_mileage": "#car-mileage, .alt-mileage",
    "car_condition": "#car-condition, .alt-condition",
    "car_description": "#car-description, .alt-description",
    "back_to_listings": "#back-to-listings, .alt-back, #return-home",
    
    # SCENARIO 6: Redirect detection
    "promo_header": "h1:has-text('Special Promo!')",
    "proceed_link": "#proceed-to-car",
    
    # SCENARIO 8: Blocked clicks
    "sticky_ad": "#sticky-ad"
}