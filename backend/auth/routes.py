from flask import render_template, redirect, url_for, flash, request, g
from flask_login import login_user, logout_user, login_required, current_user
from . import auth
from .. import db
from ..models import User
from .forms import LoginForm, RegistrationForm
from ..email import send_email

@auth.before_app_request
def before_request():
    # Placeholder for per-request hooks; removed call to non-existent ping()
    pass

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and user.verify_password(form.password.data):
            login_user(user, form.remember_me.data)
            next = request.args.get('next')
            if next is None or not next.startswith('/'):
                next = url_for('main.index')
            return redirect(next)
        
        flash('البريد الإلكتروني أو كلمة المرور غير صحيحة', 'danger')
    
    return render_template('auth/login.html', form=form)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('تم تسجيل الخروج بنجاح', 'success')
    return redirect(url_for('main.index'))

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        # Check if email already exists
        if User.query.filter_by(email=form.email.data.lower()).first():
            flash('هذا البريد الإلكتروني مسجل مسبقاً', 'danger')
            return render_template('auth/register.html', form=form)
        
        # Create new user
        user = User(
            username=form.username.data,
            email=form.email.data.lower(),
            is_admin=False,
            confirmed=False
        )
        user.password = form.password.data
        
        db.session.add(user)
        db.session.commit()
        
        # Send welcome email
        token = user.generate_confirmation_token()
        send_email(
            user.email,
            'تأكيد الحساب',
            'auth/email/confirm',
            user=user,
            token=token
        )
        
        flash('تم إرسال بريد تأكيد الحساب إلى بريدك الإلكتروني.', 'info')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html', form=form)

@auth.route('/confirm/<token>')
@login_required
def confirm(token):
    if current_user.confirmed:
        return redirect(url_for('main.index'))
    
    if current_user.confirm(token):
        current_user.confirmed = True
        db.session.commit()
        flash('تم تأكيد حسابك بنجاح!', 'success')
    else:
        flash('رابط التأكيد غير صالح أو منتهي الصلاحية.', 'danger')
    
    return redirect(url_for('main.index'))

@auth.route('/confirm')
@login_required
def resend_confirmation():
    if current_user.confirmed:
        return redirect(url_for('main.index'))
        
    token = current_user.generate_confirmation_token()
    send_email(
        current_user.email,
        'تأكيد الحساب',
        'auth/email/confirm',
        user=current_user,
        token=token
    )
    flash('تم إرسال بريد تأكيد جديد إلى بريدك الإلكتروني.', 'info')
    return redirect(url_for('main.index'))
