from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from . import db


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    is_admin = db.Column(db.Boolean, default=False)
    confirmed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    cart_items = db.relationship('CartItem', backref='user', lazy=True, cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='user', lazy=True)
    
    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')
    
    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    @classmethod
    def get(cls, user_id):
        return cls.query.get(user_id)
    
    def generate_confirmation_token(self, expiration=3600):
        # For now, we'll use a simple token generation
        # In production, use itsdangerous or similar
        import secrets
        return secrets.token_urlsafe(32)
    
    def confirm(self, token):
        return True
        
    def save(self):
        """Save the user to the database."""
        db = get_db()
        if self.id is None:
            # New user
            cursor = db.cursor()
            cursor.execute(
                'INSERT INTO users (username, email, password_hash, is_admin, confirmed) '
                'VALUES (?, ?, ?, ?, ?)',
                (self.username, self.email, self.password_hash, 
                 int(self.is_admin), int(self.confirmed))
            )
            self.id = cursor.lastrowid
        else:
            # Update existing user
            db.execute(
                'UPDATE users SET username=?, email=?, password_hash=?, '
                'is_admin=?, confirmed=? WHERE id=?',
                (self.username, self.email, self.password_hash, 
                 int(self.is_admin), int(self.confirmed), self.id)
            )
        db.commit()
        return self

class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(200))
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    category = db.relationship('Category', backref=db.backref('products', lazy=True))
    cart_items = db.relationship('CartItem', lazy=True)
    
    def __repr__(self):
        return f'<Product {self.name}>'

    @classmethod
    def get(cls, product_id):
        return cls.query.get(product_id)

class Category(db.Model):
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)
    
    def __repr__(self):
        return f'<Category {self.name}>'

    @classmethod
    def get(cls, category_id):
        return cls.query.get(category_id)

class CartItem(db.Model):
    __tablename__ = 'cart_items'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    product = db.relationship('Product', backref='cart_item')
    
    def __repr__(self):
        return f'<CartItem {self.id}>'

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')
    shipping_address = db.Column(db.Text)
    payment_method = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Order {self.id}>'

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    
    # Relationships
    product = db.relationship('Product')
    
    def __repr__(self):
        return f'<OrderItem {self.id}>'

def load_user(user_id):
    return User.query.get(int(user_id)) if user_id else None
