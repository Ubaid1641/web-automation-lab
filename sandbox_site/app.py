from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

# Load car data
with open(os.path.join(os.path.dirname(__file__), 'data', 'items.json')) as f:
    cars = json.load(f)

CARS_PER_PAGE = 5

def check_chaos():
    """Check chaos engineering config for simulated failures."""
    chaos_path = os.path.join(os.path.dirname(__file__), 'chaos.json')
    if not os.path.exists(chaos_path):
        return {}
    with open(chaos_path) as f:
        chaos = json.load(f)
    result = {}
    if chaos.get('simulate_500'):
        result['chaos_500'] = True
        return {'chaos_500': True}  # Will trigger 500 in routes
    if chaos.get('show_captcha'):
        result['chaos_captcha'] = True
    return result

def navigate(page, url, expected_selector=None):
    """Navigation helper that validates response, checks for captcha after navigation, and validates page content."""
    response = page.goto(url, wait_until="domcontentloaded")
    _validate_page_response(page, response, expected_selector)
    return response

@app.route('/')
def index():
    chaos_result = check_chaos()
    if chaos_result.get('chaos_500'):
        return "Internal Server Error", 500
    if chaos_result.get('chaos_captcha'):
        return redirect(url_for('captcha', return_to=request.full_path))
    
    search_query = request.args.get('search', '').strip().lower()
    
    # Filter cars based on search query
    filtered_cars = cars
    if search_query:
        filtered_cars = [
            car for car in cars
            if search_query in car['make'].lower() or search_query in car['model'].lower()
        ]
    
    page_num = request.args.get('page', 1, type=int)
    total_pages = (len(filtered_cars) + CARS_PER_PAGE - 1) // CARS_PER_PAGE
    start = (page_num - 1) * CARS_PER_PAGE
    end = start + CARS_PER_PAGE
    paginated_cars = filtered_cars[start:end]
    
    return render_template('listing.html', cars=paginated_cars, page=page_num, total_pages=total_pages, search_query=search_query, **chaos_result)


@app.route('/captcha')
def captcha():
    return_to = request.args.get('return_to', '/')
    return render_template('captcha.html', return_to=return_to)


@app.route('/car/<int:car_id>')
def car_detail(car_id):
    chaos_result = check_chaos()
    if chaos_result.get('chaos_500'):
        return "Internal Server Error", 500
    if chaos_result.get('chaos_captcha'):
        return redirect(url_for('captcha', return_to=request.full_path))
    
    car = next((c for c in cars if c['id'] == car_id), None)
    if not car:
        return "Car not found", 404
    return render_template('detail.html', car=car, **chaos_result)


if __name__ == '__main__':
    app.run(debug=True, port=5000)