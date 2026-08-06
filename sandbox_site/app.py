import base64
import json
import os
import random
import time

from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "data", "items.json"), "r") as f:
    cars = json.load(f)


def get_chaos():
    """Re-read chaos.json on EVERY request.

    BUGFIX: loading it once at import meant that tests which rewrite
    chaos.json while the server is already running were silently testing
    with the start-up config (i.e. testing nothing).
    """
    with open(os.path.join(BASE_DIR, "chaos.json"), "r") as f:
        return json.load(f)


random.seed(get_chaos()["random_seed"])  # seed once; re-seeding per request
# would make every request draw the same random numbers.

CARS_PER_PAGE = 5

CAPTCHA_COLORS = ["red", "blue", "green", "yellow", "purple", "orange"]
OP_SYMBOLS = {"add": "+", "sub": "-", "mul": "×"}


def check_chaos():
    """Check chaos config and return relevant flags (or a forced 500)."""
    cfg = get_chaos()
    show_cookie_banner = cfg["cookie_banner"]["enabled"]
    show_popup = (cfg["random_popup"]["enabled"]
                  and random.random() < cfg["random_popup"]["probability"])
    show_blocked_clicks = (cfg["blocked_clicks"]["enabled"]
                           and random.random() < cfg["blocked_clicks"]["probability"])
    if cfg["server_500_error"]["enabled"] and random.random() < cfg["server_500_error"]["probability"]:
        return "500_error"
    return {
        "show_cookie_banner": show_cookie_banner,
        "show_popup": show_popup,
        "blocked_clicks": show_blocked_clicks,
    }


def maybe_slow(cfg=None):
    """SCENARIO 5: random multi-second delay before responding."""
    cfg = cfg or get_chaos()
    if cfg["slow_response"]["enabled"] and random.random() < cfg["slow_response"]["probability"]:
        time.sleep(cfg["slow_response"]["delay_seconds"])


@app.route("/")
def index():
    chaos_result = check_chaos()
    if chaos_result == "500_error":
        return "Internal Server Error", 500
    maybe_slow()

    search_query = request.args.get("search", "").strip().lower()
    filtered_cars = cars
    if search_query:
        filtered_cars = [c for c in cars
                         if search_query in c["make"].lower() or search_query in c["model"].lower()]
    page = request.args.get("page", 1, type=int)
    total_pages = max(1, (len(filtered_cars) + CARS_PER_PAGE - 1) // CARS_PER_PAGE)
    start = (page - 1) * CARS_PER_PAGE
    paginated_cars = filtered_cars[start:start + CARS_PER_PAGE]
    return render_template("listing.html", cars=paginated_cars, page=page,
                           total_pages=total_pages, search_query=search_query, **chaos_result)


@app.route("/car/<int:id>")
def car_detail(id):
    cfg = get_chaos()
    # A request that just passed a captcha carries ?verified=1 so the chaos
    # engine does not re-trigger a captcha on the very same item (would be an
    # infinite loop at probability 1.0 in tests).
    just_verified = request.args.get("verified") == "1"

    # SCENARIO 3: Captcha gate (now variable: +, -, × or color-box)
    if cfg["captcha"]["enabled"] and not just_verified:
        if random.random() < cfg["captcha"]["probability"]:
            return redirect(url_for("captcha_gate", next_url=request.url))

    # SCENARIO 6: Redirect to promo page
    if cfg["redirect"]["enabled"] and random.random() < cfg["redirect"]["probability"]:
        return redirect(url_for("promo_page", next=request.url))

    chaos_result = check_chaos()
    if chaos_result == "500_error":
        return "Internal Server Error", 500
    maybe_slow(cfg)

    car = next((c for c in cars if c["id"] == id), None)
    if car is None:
        return "Car not found", 404

    # SCENARIO 7: DOM drift - serve alternate layout
    if cfg["dom_changes"]["enabled"] and random.random() < cfg["dom_changes"]["probability"]:
        return render_template("detail_alt.html", car=car, **chaos_result)
    return render_template("detail.html", car=car, **chaos_result)


@app.route("/promo")
def promo_page():
    next_url = request.args.get("next", "/")
    return render_template("promo.html", next_url=next_url)


# ---------------------------------------------------------------------------
# SCENARIO 3 — variable captcha
# ---------------------------------------------------------------------------
def _captcha_types():
    return get_chaos()["captcha"].get("types") or ["math_add"]


def _build_captcha(next_url, error=None):
    """Build a random challenge: math_add / math_sub / math_mul / color_box."""
    ctype = random.choice(_captcha_types())

    if ctype == "color_box":
        target = random.choice(CAPTCHA_COLORS)
        distractors = random.sample([c for c in CAPTCHA_COLORS if c != target], 3)
        colors = [target] + distractors
        random.shuffle(colors)
        # The token lets the SERVER verify the click without trusting the client.
        token = base64.b64encode(target.encode()).decode()
        return render_template("captcha.html", challenge_type="color_box",
                               target_color=target, colors=colors, token=token,
                               next_url=next_url, error=error)

    op = ctype.split("_", 1)[1] if ctype.startswith("math_") else "add"
    if op not in OP_SYMBOLS:
        op = "add"
    if op == "mul":
        num1, num2 = random.randint(1, 9), random.randint(1, 9)
    else:
        num1, num2 = random.randint(1, 10), random.randint(1, 10)
        if op == "sub" and num2 > num1:          # keep results non-negative
            num1, num2 = num2, num1
    return render_template("captcha.html", challenge_type="math", op=op,
                           op_symbol=OP_SYMBOLS[op], num1=num1, num2=num2,
                           next_url=next_url, error=error)


@app.route("/captcha", methods=["GET", "POST"])
def captcha_gate():
    if request.method == "POST":
        # BUGFIX: the form POSTs to /captcha with NO query string, so next_url
        # must come from the FORM BODY. Reading request.args here always fell
        # back to '/' and dumped every solved captcha on the home page — that
        # is exactly why cars 1/5/7/14/18 were lost in the log.
        next_url = request.form.get("next_url") or request.args.get("next_url") or "/"
        challenge = request.form.get("challenge_type", "math")
        ok = False

        if challenge == "color_box":
            try:
                expected = base64.b64decode(request.form.get("token", "")).decode()
            except Exception:
                expected = None
            ok = expected is not None and request.form.get("clicked_color") == expected
        else:
            try:
                num1 = int(request.form.get("num1", 0))
                num2 = int(request.form.get("num2", 0))
                op = request.form.get("op", "add")
                if op == "sub":
                    expected = num1 - num2
                elif op == "mul":
                    expected = num1 * num2
                else:
                    expected = num1 + num2
                ok = request.form.get("answer", "").strip() == str(expected)
            except ValueError:
                ok = False

        if ok:
            sep = "&" if "?" in next_url else "?"
            return redirect(f"{next_url}{sep}verified=1")
        return _build_captcha(next_url, error="Wrong answer — try again.")

    next_url = request.args.get("next_url", "/")
    return _build_captcha(next_url)


if __name__ == "__main__":
    app.run(debug=True, port=5000)