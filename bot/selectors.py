"""Selectors for the Resilient Web Automation Bot.
All CSS selectors are centralized here for easy maintenance.
Matches the actual HTML structure in sandbox_site/templates/.
Includes fallback selectors for DOM changes scenario.
"""

# List Page Selectors (matching sandbox_site/templates/listing.html)
CAR_LIST = "#car-list"  # The UL container holding all cars
CAR_CARD = "li.car-card"  # Each car item in the list
CAR_LINK = "li.car-card a.car-link"  # Link inside each car card
NEXT_PAGE = "a#next-page"  # Next pagination link by ID
NEXT_PAGE_FALLBACK = "a:has-text('Next')"  # Fallback for DOM changes

# Detail Page Selectors (matching sandbox_site/templates/detail.html)
CAR_TITLE = "h1#car-title"  # Car title with ID
CAR_PRICE = "p#car-price"  # Price paragraph with ID
CAR_MILEAGE = "p#car-mileage"  # Mileage paragraph with ID
CAR_CONDITION = "p#car-condition"  # Condition paragraph with ID
CAR_DESCRIPTION = "p#car-description"  # Description paragraph with ID
CAR_DESCRIPTION_FALLBACK = "p"  # Fallback

# Cookie Banner Selectors (matching base.html)
COOKIE_BANNER = "#cookie-banner"  # Cookie consent banner
ACCEPT_COOKIES = "#accept-cookies"  # Accept button
ACCEPT_COOKIES_FALLBACK = "button:has-text('Accept')"  # Fallback

# Popup Selectors (matching base.html popup template)
NEWSLETTER_POPUP = "#newsletter-popup"  # Newsletter modal
CLOSE_POPUP = "#close-popup"  # Close button
CLOSE_POPUP_FALLBACK = "button:has-text('Close')"  # Fallback
POPUP_OVERLAY = "#newsletter-popup-overlay"  # Overlay container

# Captcha Selectors (matching captcha.html)
CAPTCHA_PAGE_INDICATOR = "#challenge-type-label"  # Indicates captcha page
CHALLENGE_TYPE_INPUT = "input[name='challenge_type']"  # Hidden input with type
MATH_QUESTION = "#math-question"  # Math challenge question text
MATH_ANSWER = "#math-answer"  # Math challenge input field
RED_TARGET = "#red-target"  # Visual challenge red box
VISUAL_ANSWER = "input[name='visual_answer']"  # Visual challenge hidden input
TIMED_BUTTON = "#timed-btn"  # Timed challenge button
TIMED_ANSWER = "input[name='timed_answer']"  # Timed challenge hidden input
CAPTCHA_SUBMIT = "#submit-btn"  # Captcha form submit button
