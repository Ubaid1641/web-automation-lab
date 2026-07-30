def navigate(page, url, expected_selector=None):
    """Navigation helper that validates response, checks for captcha after navigation, and validates page content."""
    response = page.goto(url, wait_until="domcontentloaded")
    _validate_page_response(page, response, expected_selector)
    return response

@app.route('/')
def index():
    chaos_result = check_chaos()
    if chaos_result == '500_error':
        return "Internal Server Error", 500
    if chaos_result == 'captcha':
        return redirect(url_for('captcha', return_to=request.full_path))
    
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