import json
import random
import time
import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# FIX: Resolve paths relative to this file's location
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, 'data', 'items.json'), 'r') as f:
    cars = json.load(f)

with open(os.path.join(BASE_DIR, 'chaos.json'), 'r') as f:
    chaos_config = json.load(f)

random.seed(chaos_config['random_seed'])
CARS_PER_PAGE = 5

def check_chaos():
    """Check chaos config and return relevant flags."""
    show_cookie_banner = chaos_config['cookie_banner']['enabled']
    show_popup = False
    if chaos_config['random_popup']['enabled']:
        show_popup = random.random() < chaos_config['random_popup']['probability']
    
    # SCENARIO 8: Blocked clicks flag
    show_blocked_clicks = False
    if chaos_config['blocked_clicks']['enabled']:
        show_blocked_clicks = random.random() < chaos_config['blocked_clicks']['probability']
    
    # SCENARIO 4: Server 500 error
    if chaos_config['server_500_error']['enabled']:
        if random.random() < chaos_config['server_500_error']['probability']:
            return '500_error'
            
    return {
        'show_cookie_banner': show_cookie_banner,
        'show_popup': show_popup,
        'blocked_clicks': show_blocked_clicks
    }

@app.route('/')
def index():
    chaos_result = check_chaos()
    if chaos_result == '500_error':
        return "Internal Server Error", 500
    
    # SCENARIO 5: Slow response
    if chaos_config['slow_response']['enabled']:
        if random.random() < chaos_config['slow_response']['probability']:
            time.sleep(chaos_config['slow_response']['delay_seconds'])

    search_query = request.args.get('search', '').strip().lower()
    filtered_cars = cars
    if search_query:
        filtered_cars = [
            car for car in cars
            if search_query in car['make'].lower() or search_query in car['model'].lower()
        ]
    
    page = request.args.get('page', 1, type=int)
    total_pages = max(1, (len(filtered_cars) + CARS_PER_PAGE - 1) // CARS_PER_PAGE)
    start = (page - 1) * CARS_PER_PAGE
    end = start + CARS_PER_PAGE
    paginated_cars = filtered_cars[start:end]
    
    return render_template('listing.html', cars=paginated_cars, page=page, total_pages=total_pages, search_query=search_query, **chaos_result)

@app.route('/car/<int:id>')
def car_detail(id):
    # SCENARIO 3: Captcha gate
    if chaos_config['captcha']['enabled']:
        if random.random() < chaos_config['captcha']['probability']:
            return redirect(url_for('captcha_gate', next_url=request.url))

    # SCENARIO 6: Redirect to promo page
    if chaos_config['redirect']['enabled']:
        if random.random() < chaos_config['redirect']['probability']:
            return redirect(url_for('promo_page', next=request.url))

    chaos_result = check_chaos()
    if chaos_result == '500_error':
        return "Internal Server Error", 500
    
    # SCENARIO 5: Slow response
    if chaos_config['slow_response']['enabled']:
        if random.random() < chaos_config['slow_response']['probability']:
            time.sleep(chaos_config['slow_response']['delay_seconds'])

    car = next((c for c in cars if c['id'] == id), None)
    if car is None:
        return "Car not found", 404
    
    # SCENARIO 7: DOM drift - serve alternate layout
    if chaos_config['dom_changes']['enabled']:
        if random.random() < chaos_config['dom_changes']['probability']:
            return render_template('detail_alt.html', car=car, **chaos_result)
            
    return render_template('detail.html', car=car, **chaos_result)

# SCENARIO 6: Promo page route
@app.route('/promo')
def promo_page():
    next_url = request.args.get('next', '/')
    return render_template('promo.html', next_url=next_url)

# SCENARIO 3: Captcha gate route
@app.route('/captcha', methods=['GET', 'POST'])
def captcha_gate():
    next_url = request.args.get('next_url', '/')
    if request.method == 'POST':
        num1 = int(request.form.get('num1', 0))
        num2 = int(request.form.get('num2', 0))
        user_answer = request.form.get('answer', '')
        
        if user_answer.strip() == str(num1 + num2):
            return redirect(next_url)
        else:
            return render_template('captcha.html', num1=num1, num2=num2, next_url=next_url, error="Wrong answer, try again.")
            
    num1 = random.randint(1, 10)
    num2 = random.randint(1, 10)
    return render_template('captcha.html', num1=num1, num2=num2, next_url=next_url, error=None)

if __name__ == '__main__':
    app.run(debug=True, port=5000)