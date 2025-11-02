import os
import json
from datetime import datetime
from flask import Flask, render_template, current_app
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask_migrate import Migrate
from config import Config

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
mail = Mail()
migrate = Migrate()

def get_db():
    """Get the database session."""
    return db.session

# Import models here to avoid circular imports
from .models import User, Product, Category, CartItem, Order, OrderItem

# Custom JSON encoder to handle datetime objects
class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

def create_app(config_class=Config):
    """Create and configure the Flask application."""
    # Ensure templates resolve to project-level `templates/` and static to `backend/static`
    app = Flask(
        __name__,
        template_folder='../templates',
        static_folder='static'
    )
    app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)
    
    # Register user loader
    from .models import load_user
    login_manager.user_loader(load_user)
    
    # Register blueprints
    from .auth import auth as auth_blueprint
    from .routes import main as main_blueprint
    from .cart import cart_bp as cart_blueprint
    from .checkout import checkout_bp as checkout_blueprint
    
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    app.register_blueprint(cart_blueprint, url_prefix='')
    app.register_blueprint(checkout_blueprint, url_prefix='/checkout')
    app.register_blueprint(main_blueprint, url_prefix='')
    
    # Add template filters
    @app.template_filter('from_json')
    def from_json_filter(value):
        if not value:
            return {}
        if isinstance(value, str):
            return json.loads(value)
        return value

    # Error handlers (simple fallback; can be replaced with a template when available)
    @app.errorhandler(404)
    def not_found_error(error):
        return "Page not found", 404
        
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create admin user if it doesn't exist
        admin = User.query.filter_by(email=app.config.get('ADMIN_EMAIL', 'admin@viora.com')).first()
        if not admin:
            admin = User(
                username=app.config.get('ADMIN_USERNAME', 'admin'),
                email=app.config.get('ADMIN_EMAIL', 'admin@viora.com'),
                is_admin=True,
                confirmed=True
            )
            admin.password = app.config.get('ADMIN_PASSWORD', 'admin123')
            try:
                db.session.add(admin)
                db.session.commit()
                print("Admin user created successfully")
            except Exception as e:
                db.session.rollback()
                print(f"Error creating admin user: {e}")
    
    return app
