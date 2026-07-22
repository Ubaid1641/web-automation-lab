import json
import random
from flask import Flask, render_template

app = Flask(__name__)

# Load data and chaos config
with open('data/items.json', 'r') as f:
    cars = json.load(f)

with open('chaos.json', 'r') as f:
    chaos_config = json.load(f)

# Set random seed for reproducibility
random.seed(chaos_config['random_seed'])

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
    
    return {
        'show_cookie_banner': show_cookie_banner,
        'show_popup': show_popup
    }

@app.route('/')
def index():
    chaos_result = check_chaos()
    if chaos_result == '500_error':
        return "Internal Server Error", 500
    return render_template('index.html', cars=cars, **chaos_result)

@app.route('/car/<int:id>')
def car_detail(id):
    chaos_result = check_chaos()
    if chaos_result == '500_error':
        return "Internal Server Error", 500
    car = next((c for c in cars if c['id'] == id), None)
    if car is None:
        return "Car not found", 404
    return render_template('detail.html', car=car, **chaos_result)

if __name__ == '__main__':
    app.run(debug=True)
