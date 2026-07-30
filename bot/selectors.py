"""
Centralized CSS selectors for the Resilient Web Automation Lab.
All selectors used by the bot are defined here to avoid hardcoding in logic files.
"""

class Selectors:
    """Container for all CSS selectors used in the car listing automation."""

    # --- Cookie Banner ---
    COOKIE_BANNER = "#cookie-banner"
    ACCEPT_COOKIES = "#accept-cookies"

    # --- Popups ---
    NEWSLETTER_POPUP = "#newsletter-popup"
    CLOSE_POPUP = "#close-popup"
    POPUP_OVERLAY = "#newsletter-popup-overlay"

    # --- Captcha ---
    CAPTCHA_CHECKBOX = "#captcha-check"
    CAPTCHA_SUBMIT = "#captcha-submit"
    CAPTCHA_CONTAINER = "#captcha-check"

    # --- Navigation & Pagination ---
    NAVIGATION_LINKS = "nav a"
    VIEW_CARS_LINK = "a[href*='listings'], a[href*='cars']"
    NEXT_BUTTON = "#next-page, a:contains('Next'), .next-page, [rel='next']"
    PREV_BUTTON = "#prev-page, a:contains('Previous'), .prev-page"

    # --- Car Listing Page ---
    CAR_LISTINGS_CONTAINER = "#car-list, .car-listing, .listings-grid"
    CAR_ITEM = ".car-card, .car-item, .listing-item"
    CAR_LINK = ".car-link, .car-card a, .car-item a"
    CAR_TITLE = ".car-title, h2.card-title"
    
    # --- Car Detail Page ---
    CAR_DETAIL_CONTAINER = "#content, .detail-container, .car-detail-page"
    CAR_DETAIL_HEADING = "#car-title, h1.detail-title"
    
    # Specific Data Fields
    MAKE = ".car-make, span[data-field='make'], .detail-make"
    MODEL = ".car-model, span[data-field='model'], .detail-model"
    YEAR = ".car-year, span[data-field='year'], .detail-year"
    PRICE = "#car-price, .car-price, span[data-field='price'], .detail-price, .price-tag"
    MILEAGE = "#car-mileage, .car-mileage, span[data-field='mileage'], .detail-mileage"
    DESCRIPTION = "#car-description, .car-description, p.description, div.details-text"
    CONDITION = "#car-condition, .car-condition"
    
    # --- Error Indicators (for health checks) ---
    ERROR_PAGE_INDICATOR = ".error-page, .server-error, h1:contains('500'), h1:contains('Error')"
