import json
import random
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Load data and chaos config
with open('data/items.json', 'r') as f:
    cars = json.load(f)

with open('chaos.json', 'r') as f:
    chaos_config = json.load(f)

# Set random seed for reproducibility
random.seed(chaos_config['random_seed'])
CARS_PER_PAGE = 5

def check_chaos():
    """Check chaos config and return relevant flags."""
    show_cookie_banner = chaos_config['cookie_banner']['enabled']
    show_popup = False
    if chaos_config['random_popup']['enabled']:
        show_popup = random.random() < chaos_config['random_popup']['probability']
    
    # Check for 500 error
    if chaos_config['server_500_error']['enabled']:
        if random.random() < chaos_config['server_500_error']['probability']:
            return '500_error'
    
    # Check for simulated captcha
    if chaos_config.get('simulated_captcha', {}).get('enabled', False):
        if random.random() < chaos_config['simulated_captcha']['probability']:
            return 'captcha'
    
    return {
        'show_cookie_banner': show_cookie_banner,
        'show_popup': show_popup
    }

@app.route('/')
def index():
    chaos_result = check_chaos()
    if chaos_result == '500_error':
        return "Internal Server Error", 500
    if chaos_result == 'captcha':
        return redirect(url_for('captcha', return_to='/'))
    
    search_query = request.args.get('search', '').strip().lower()
    
    # Filter cars based on search query
    filtered_cars = cars
    if search_query:
        filtered_cars = [
            car for car in cars
            if search_query in car['make'].lower() or search_query in car['model'].lower()
        ]
    
    page = request.args.get('page', 1, type=int)
    total_pages = (len(filtered_cars) + CARS_PER_PAGE - 1) // CARS_PER_PAGE
    start = (page - 1) * CARS_PER_PAGE
    end = start + CARS_PER_PAGE
    paginated_cars = filtered_cars[start:end]
    
    return render_template('listing.html', cars=paginated_cars, page=page, total_pages=total_pages, search_query=search_query, **chaos_result)

@app.route('/car/<int:id>')
def car_detail(id):
    chaos_result = check_chaos()
    if chaos_result == '500_error':
        return "Internal Server Error", 500
    if chaos_result == 'captcha':
        return redirect(url_for('captcha', return_to=f'/car/{id}'))
    car = next((c for c in cars if c['id'] == id), None)
    if car is None:
        return "Car not found", 404
    return render_template('detail.html', car=car, **chaos_result)

@app.route('/captcha')
def captcha():
    return_to = request.args.get('return_to', '/')
    return render_template('captcha.html', return_to=return_to)

@app.route('/captcha/submit', methods=['POST'])
def captcha_submit():
    return_to = request.form.get('return_to', '/')
    return redirect(return_to)

if __name__ == '__main__':
    app.run(debug=True)
