from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from . import main
from .. import db
from ..models import Product, Category

@main.route('/')
def index():
    """Home page route."""
    # Get featured products
    featured_products = Product.query.filter_by(is_featured=True).limit(4).all()
    
    # Get categories for navigation
    categories = Category.query.all()
    
    return render_template('main/index.html', 
                         featured_products=featured_products,
                         categories=categories)

@main.route('/about')
def about():
    """About page route."""
    return render_template('main/about.html')

@main.route('/contact')
def contact():
    """Contact page route."""
    return render_template('main/contact.html')

@main.route('/shop')
def shop():
    """Shop page route."""
    page = request.args.get('page', 1, type=int)
    category_id = request.args.get('category_id', type=int)
    
    # Build query
    query = Product.query
    
    # Filter by category if specified
    if category_id:
        query = query.filter_by(category_id=category_id)
    
    # Paginate results
    products = query.paginate(page=page, per_page=12, error_out=False)
    
    # Get categories for filtering
    categories = Category.query.all()
    
    return render_template('main/shop.html', 
                         products=products,
                         categories=categories,
                         current_category=category_id)

@main.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page route."""
    product = Product.query.get_or_404(product_id)
    related_products = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id
    ).limit(4).all()
    
    return render_template('main/product_detail.html',
                         product=product,
                         related_products=related_products)

@main.route('/search')
def search():
    """Search products route."""
    query = request.args.get('q', '')
    
    if not query:
        return redirect(url_for('main.shop'))
    
    # Search in product name and description
    products = Product.query.filter(
        (Product.name.ilike(f'%{query}%')) |
        (Product.description.ilike(f'%{query}%'))
    ).all()
    
    return render_template('main/search_results.html',
                         query=query,
                         products=products)

@main.route('/profile')
@login_required
def profile():
    """User profile page."""
    return render_template('main/profile.html')
