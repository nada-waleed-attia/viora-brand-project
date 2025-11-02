from flask import current_app, render_template, url_for
from flask_mail import Message
from . import mail
from threading import Thread
from datetime import datetime
import os
import json

def send_async_email(app, msg):
    with app.app_context():
        try:
            mail.send(msg)
        except Exception as e:
            app.logger.error(f'Failed to send email: {str(e)}')

def send_email(to, subject, template, **kwargs):
    """
    Send an email asynchronously
    
    Args:
        to: Recipient email address
        subject: Email subject
        template: Template name without extension
        **kwargs: Variables to pass to the template
    """
    app = current_app._get_current_object()
    
    # Add site name and year to template variables
    kwargs.setdefault('site_name', current_app.config['SITE_NAME'])
    kwargs.setdefault('current_year', datetime.utcnow().year)
    
    msg = Message(
        f"{current_app.config['MAIL_SUBJECT_PREFIX']} {subject}",
        sender=current_app.config['MAIL_DEFAULT_SENDER'],
        recipients=[to]
    )
    
    try:
        # Render both HTML and plain text versions
        msg.body = render_template(f'email/{template}.txt', **kwargs)
        msg.html = render_template(f'email/{template}.html', **kwargs)
        
        # Send email asynchronously
        if not current_app.testing:  # Don't send emails during testing
            thr = Thread(target=send_async_email, args=[app, msg])
            thr.start()
            return thr
        return None
    except Exception as e:
        current_app.logger.error(f'Error rendering email template {template}: {str(e)}')
        raise

def send_order_confirmation(order):
    """Send order confirmation email to customer"""
    shipping = order.shipping_address
    if isinstance(shipping, str):
        shipping = json.loads(shipping)
    
    send_email(
        to=shipping['email'],
        subject=f'تأكيد الطلب #{order.id}',
        template='order_confirmation',
        order=order,
        shipping=shipping,
        site_url=url_for('main.index', _external=True)
    )

def send_order_status_update(order, status):
    """Send order status update email to customer"""
    shipping = order.shipping_address
    if isinstance(shipping, str):
        shipping = json.loads(shipping)
    
    status_messages = {
        'processing': 'جاري معالجة طلبك',
        'shipped': 'تم شحن طلبك',
        'delivered': 'تم تسليم طلبك',
        'cancelled': 'تم إلغاء طلبك'
    }
    
    send_email(
        to=shipping['email'],
        subject=f'تحديث حالة الطلب #{order.id} - {status_messages.get(status, status)}',
        template='order_status_update',
        order=order,
        status=status,
        status_message=status_messages.get(status, status),
        site_url=url_for('main.index', _external=True)
    )

def send_password_reset(user):
    """Send password reset email to user"""
    token = user.get_reset_password_token()
    send_email(
        to=user.email,
        subject='إعادة تعيين كلمة المرور',
        template='reset_password',
        user=user,
        token=token,
        reset_url=url_for('auth.reset_password', token=token, _external=True)
    )

def send_email_verification(user):
    """Send email verification link to user"""
    token = user.get_email_verification_token()
    send_email(
        to=user.email,
        subject='تفعيل حسابك',
        template='verify_email',
        user=user,
        token=token,
        verify_url=url_for('auth.verify_email', token=token, _external=True)
    )
