from flask import Blueprint, render_template, send_from_directory, request, jsonify
from ..models import Product, Category, User
import os

main = Blueprint('main', __name__)

# Home page
@main.route('/')
def home():
    # Get featured products
    featured_products = Product.query.limit(6).all()
    categories = Category.query.all()
    return render_template('viora.html', 
                         featured_products=featured_products,
                         categories=categories)

# Specific page routes
@main.route('/men.html')
def men():
    products = Product.query.join(Category).filter(Category.name.in_(['Fresh Vibes', 'Summer Vibes', 'Night Vibes', 'Winter Vibes'])).all()
    return render_template('men.html', products=products)

@main.route('/women.html')
def women():
    products = Product.query.join(Category).filter(Category.name.in_(['Fresh Vibes', 'Summer Vibes', 'Night Vibes', 'Winter Vibes'])).all()
    return render_template('women.html', products=products)

@main.route('/children.html')
def children():
    products = Product.query.join(Category).filter(Category.name == 'Children').all()
    return render_template('children.html', products=products)

@main.route('/offers.html')
def offers():
    # Get products with discounts (you can add discount logic here)
    products = Product.query.limit(8).all()
    return render_template('offers.html', products=products)

@main.route('/about-us.html')
def about_us():
    return render_template('about-us.html')

@main.route('/contact-us.html')
def contact_us():
    return render_template('contact-us.html')

@main.route('/product-details.html')
def product_details():
    product_id = request.args.get('product', type=int)
    if product_id:
        product = Product.query.get_or_404(product_id)
        related_products = Product.query.filter(
            Product.category_id == product.category_id,
            Product.id != product.id
        ).limit(4).all()
        return render_template('product-details.html', 
                             product=product,
                             related_products=related_products)
    return render_template('product-details.html')

@main.route('/fresh-vibes.html')
def fresh_vibes():
    products = Product.query.join(Category).filter(Category.name == 'Fresh Vibes').all()
    return render_template('fresh-vibes.html', products=products)

# API endpoints
@main.route('/api/products')
def api_products():
    category_id = request.args.get('category_id', type=int)
    products_query = Product.query
    
    if category_id:
        products_query = products_query.filter_by(category_id=category_id)
    
    products = products_query.all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'description': p.description,
        'price': p.price,
        'stock': p.stock,
        'image_url': p.image_url,
        'category_id': p.category_id
    } for p in products])

@main.route('/api/categories')
def api_categories():
    categories = Category.query.all()
    return jsonify([{
        'id': c.id,
        'name': c.name,
        'description': c.description
    } for c in categories])

# Dynamic page routing (fallback)
@main.route('/<page>')
def show_page(page):
    valid_pages = [
        'about-us', 'cart', 'checkout', 'children', 'contact-us',
        'fresh-vibes', 'login', 'men', 'offers', 'product-details',
        'register', 'women'
    ]
    
    if page in valid_pages:
        return render_template(f'{page}.html')
    return "Page not found", 404

# Serve static files
@main.route('/static/<path:directory>/<path:filename>')
def serve_static(directory, filename):
    return send_from_directory(f'static/{directory}', filename)
