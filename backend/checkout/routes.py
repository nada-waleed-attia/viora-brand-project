from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from .. import db
from ..models import Order, OrderItem, Product, CartItem
from . import checkout_bp
from .forms import ShippingForm, PaymentForm
from ..email import send_email
from datetime import datetime
import json

@checkout_bp.route('/shipping', methods=['GET', 'POST'])
@login_required
def shipping():
    # Check if cart is empty
    if current_user.cart_items.count() == 0:
        flash('سلة التسوق فارغة', 'warning')
        return redirect(url_for('cart.view_cart'))
    
    form = ShippingForm()
    
    # Pre-fill form with user data if available
    if request.method == 'GET' and current_user.shipping_address:
        form = ShippingForm(data=json.loads(current_user.shipping_address))
    
    if form.validate_on_submit():
        # Save shipping info to session
        shipping_data = {
            'first_name': form.first_name.data,
            'last_name': form.last_name.data,
            'email': form.email.data,
            'phone': form.phone.data,
            'address': form.address.data,
            'city': form.city.data,
            'country': form.country.data,
            'postal_code': form.postal_code.data,
            'notes': form.notes.data
        }
        
        # Save shipping info to user profile if requested
        if form.save_info.data:
            current_user.shipping_address = json.dumps(shipping_data)
            db.session.commit()
        
        return redirect(url_for('checkout.payment'))
    
    return render_template('checkout/shipping.html', form=form)

@checkout_bp.route('/payment', methods=['GET', 'POST'])
@login_required
def payment():
    # Check if shipping info is complete
    if 'shipping' not in request.args and not current_user.shipping_address:
        return redirect(url_for('checkout.shipping'))
    
    form = PaymentForm()
    
    # Calculate order total
    cart_items = current_user.cart_items.join(Product).all()
    subtotal = sum(item.product.price * item.quantity for item in cart_items)
    shipping_cost = 50  # Fixed shipping cost
    total = subtotal + shipping_cost
    
    if form.validate_on_submit():
        # Create order
        order = Order(
            user_id=current_user.id,
            total_amount=total,
            status='processing',
            shipping_address=current_user.shipping_address or json.dumps(request.form.to_dict()),
            payment_method='credit_card',
        )
        
        db.session.add(order)
        db.session.flush()  # Get the order ID
        
        # Add order items
        for item in cart_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.product.price
            )
            db.session.add(order_item)
            
            # Update product stock
            item.product.stock -= item.quantity
        
        # Clear cart
        CartItem.query.filter_by(user_id=current_user.id).delete()
        
        # Commit all changes
        db.session.commit()
        
        # Send order confirmation email
        send_order_confirmation(order)
        
        flash('تم تأكيد طلبك بنجاح!', 'success')
        return redirect(url_for('checkout.confirmation', order_id=order.id))
    
    return render_template('checkout/payment.html', 
                         form=form, 
                         subtotal=subtotal, 
                         shipping_cost=shipping_cost, 
                         total=total)

def send_order_confirmation(order):
    # This function sends an order confirmation email
    send_email(
        subject='تأكيد طلبك #{}'.format(order.id),
        to=order.user.email,
        template='email/order_confirmation',
        order=order,
        user=order.user
    )

@checkout_bp.route('/confirmation/<int:order_id>')
@login_required
def confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Verify that the order belongs to the current user
    if order.user_id != current_user.id and not current_user.is_admin:
        flash('غير مصرح بالوصول إلى هذه الصفحة', 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('checkout/confirmation.html', order=order)
