from flask import render_template, redirect, url_for, flash, jsonify, request, session
from flask_login import login_required, current_user
from .. import db
from ..models import Product, CartItem
from . import cart_bp
import json

@cart_bp.route('/cart')
def view_cart():
    if current_user.is_authenticated:
        # Get cart items from database for logged-in users
        cart_items = CartItem.query.filter_by(user_id=current_user.id).all()
        total = sum(item.product.price * item.quantity for item in cart_items)
    else:
        # Get cart items from session for guests
        cart = session.get('cart', {})
        product_ids = [int(pid) for pid in cart.keys()]
        products = Product.query.filter(Product.id.in_(product_ids)).all()
        
        cart_items = []
        for product in products:
            cart_items.append({
                'product': product,
                'quantity': cart[str(product.id)]
            })
        total = sum(item['product'].price * item['quantity'] for item in cart_items)
    
    return render_template('cart/view.html', cart_items=cart_items, total=total)

@cart_bp.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get('quantity', 1))
    
    if current_user.is_authenticated:
        # Add to database for logged-in users
        cart_item = CartItem.query.filter_by(
            user_id=current_user.id,
            product_id=product_id
        ).first()
        
        if cart_item:
            cart_item.quantity += quantity
        else:
            cart_item = CartItem(
                user_id=current_user.id,
                product_id=product_id,
                quantity=quantity
            )
            db.session.add(cart_item)
        
        db.session.commit()
        cart_count = sum(item.quantity for item in CartItem.query.filter_by(user_id=current_user.id))
    else:
        # Add to session for guests
        cart = session.get('cart', {})
        cart[str(product_id)] = cart.get(str(product_id), 0) + quantity
        session['cart'] = cart
        cart_count = sum(cart.values())
    
    if request.is_json:
        return jsonify({
            'success': True,
            'message': 'تمت إضافة المنتج إلى السلة',
            'cart_count': cart_count
        })
    
    flash('تمت إضافة المنتج إلى السلة', 'success')
    return redirect(request.referrer or url_for('main.index'))

@cart_bp.route('/cart/update/<int:product_id>', methods=['POST'])
@login_required
def update_cart(product_id):
    quantity = int(request.form.get('quantity', 1))
    
    if current_user.is_authenticated:
        cart_item = CartItem.query.filter_by(
            user_id=current_user.id,
            product_id=product_id
        ).first_or_404()
        
        if quantity <= 0:
            db.session.delete(cart_item)
        else:
            cart_item.quantity = quantity
        
        db.session.commit()
    else:
        cart = session.get('cart', {})
        if quantity <= 0:
            cart.pop(str(product_id), None)
        else:
            cart[str(product_id)] = quantity
        session['cart'] = cart
    
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/cart/remove/<int:product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    if current_user.is_authenticated:
        cart_item = CartItem.query.filter_by(
            user_id=current_user.id,
            product_id=product_id
        ).first_or_404()
        
        db.session.delete(cart_item)
        db.session.commit()
    else:
        cart = session.get('cart', {})
        cart.pop(str(product_id), None)
        session['cart'] = cart
    
    if request.is_json:
        return jsonify({
            'success': True,
            'message': 'تمت إزالة المنتج من السلة'
        })
    
    flash('تمت إزالة المنتج من السلة', 'success')
    return redirect(url_for('cart.view_cart'))

@cart_bp.route('/api/cart/count')
def get_cart_count():
    if current_user.is_authenticated:
        count = sum(item.quantity for item in current_user.cart_items)
    else:
        cart = session.get('cart', {})
        count = sum(cart.values())
    
    return jsonify({'count': count})
