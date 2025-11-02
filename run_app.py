from flask import Flask, jsonify, render_template, send_from_directory, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask_migrate import Migrate
import os
import sqlite3
from datetime import datetime, timezone

# Create a simple Flask app
base_dir = os.path.abspath(os.path.dirname(__file__))
template_dir = os.path.join(base_dir, 'templates')
static_dir = os.path.join(base_dir, 'backend', 'static')

app = Flask(__name__, 
            template_folder=template_dir,
            static_folder=static_dir)

app.config['SECRET_KEY'] = 'dev-key-123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///viora.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['DEBUG'] = True

# Serve static files from the backend/static directory
@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory(static_dir, path)

# Serve favicon without modifying templates
@app.route('/favicon.ico')
def favicon():
    images_dir = os.path.join(static_dir, 'images')
    return send_from_directory(images_dir, 'viora-logo.jpeg', mimetype='image/jpeg')

# Simple SQLite helpers for order persistence
DB_PATH = os.path.join(base_dir, 'app.db')
ORDERS_TABLE = 'web_orders'
ORDER_ITEMS_TABLE = 'web_order_items'

def init_orders_tables():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    cur = conn.cursor()
    # Improve concurrency: WAL + busy timeout
    try:
        cur.execute("PRAGMA journal_mode=WAL;")
        cur.execute("PRAGMA busy_timeout=5000;")
    except Exception:
        pass
    cur.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {ORDERS_TABLE} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT,
            email TEXT,
            phone1 TEXT,
            phone2 TEXT,
            governorate TEXT,
            address TEXT,
            notes TEXT,
            subtotal REAL,
            shipping REAL,
            total REAL,
            created_at TEXT
        )
        """
    )
    cur.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {ORDER_ITEMS_TABLE} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id TEXT,
            product_name TEXT,
            price REAL,
            quantity INTEGER,
            image_url TEXT,
            FOREIGN KEY(order_id) REFERENCES {ORDERS_TABLE}(id) ON DELETE CASCADE
        )
        """
    )
    conn.commit()
    conn.close()

@app.route('/api/orders', methods=['POST'])
def api_create_order():
    data = request.get_json(silent=True) or {}
    items = data.get('orderItems', [])

    # Calculate totals safely from items
    subtotal = 0.0
    for it in items:
        try:
            price = float(it.get('price', 0))
            qty = int(it.get('quantity', 1) or 1)
        except Exception:
            price, qty = 0.0, 1
        subtotal += price * qty
    shipping = 50.0
    total = subtotal + shipping

    conn = sqlite3.connect(DB_PATH, timeout=10)
    cur = conn.cursor()
    try:
        cur.execute("PRAGMA busy_timeout=5000;")
    except Exception:
        pass
    try:
        cur.execute(
            f"""
            INSERT INTO {ORDERS_TABLE} (full_name, email, phone1, phone2, governorate, address, notes, subtotal, shipping, total, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get('fullName'),
                data.get('email'),
                data.get('phone1'),
                data.get('phone2'),
                data.get('governorate'),
                data.get('address'),
                data.get('notes'),
                subtotal,
                shipping,
                total,
                datetime.now(timezone.utc).isoformat()
            )
        )
    except sqlite3.OperationalError as e:
        if 'no such table' in str(e).lower():
            conn.close()
            init_orders_tables()
            conn = sqlite3.connect(DB_PATH, timeout=10)
            cur = conn.cursor()
            try:
                cur.execute("PRAGMA busy_timeout=5000;")
            except Exception:
                pass
            cur.execute(
                f"""
                INSERT INTO {ORDERS_TABLE} (full_name, email, phone1, phone2, governorate, address, notes, subtotal, shipping, total, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data.get('fullName'),
                    data.get('email'),
                    data.get('phone1'),
                    data.get('phone2'),
                    data.get('governorate'),
                    data.get('address'),
                    data.get('notes'),
                    subtotal,
                    shipping,
                    total,
                    datetime.now(timezone.utc).isoformat()
                )
            )
        else:
            conn.close()
            raise
    order_id = cur.lastrowid

    for it in items:
        cur.execute(
            f"""
            INSERT INTO {ORDER_ITEMS_TABLE} (order_id, product_id, product_name, price, quantity, image_url)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                order_id,
                str(it.get('id') or ''),
                it.get('name'),
                float(it.get('price', 0) or 0),
                int(it.get('quantity', 1) or 1),
                it.get('image')
            )
        )

    conn.commit()
    conn.close()

    return jsonify({
        'ok': True,
        'order_id': order_id,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total
    }), 201

@app.route('/api/orders', methods=['GET'])
def api_list_orders():
    # Open read-only to avoid write locks if DB Browser is open
    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=5)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(f"SELECT * FROM {ORDERS_TABLE} ORDER BY id DESC")
    except sqlite3.OperationalError as e:
        if 'no such table' in str(e).lower():
            return jsonify({'ok': True, 'orders': []})
        raise
    orders_rows = cur.fetchall()
    order_ids = [row['id'] for row in orders_rows]
    items_map = {oid: [] for oid in order_ids}
    if order_ids:
        qmarks = ','.join('?' for _ in order_ids)
        cur.execute(f"SELECT * FROM {ORDER_ITEMS_TABLE} WHERE order_id IN ({qmarks}) ORDER BY id", order_ids)
        for r in cur.fetchall():
            items_map[r['order_id']].append({
                'id': r['id'],
                'product_id': r['product_id'],
                'product_name': r['product_name'],
                'price': r['price'],
                'quantity': r['quantity'],
                'image_url': r['image_url'],
            })
    conn.close()
    orders = []
    for row in orders_rows:
        orders.append({
            'id': row['id'],
            'full_name': row['full_name'],
            'email': row['email'],
            'phone1': row['phone1'],
            'phone2': row['phone2'],
            'governorate': row['governorate'],
            'address': row['address'],
            'notes': row['notes'],
            'subtotal': row['subtotal'],
            'shipping': row['shipping'],
            'total': row['total'],
            'created_at': row['created_at'],
            'items': items_map.get(row['id'], [])
        })
    return jsonify({'ok': True, 'orders': orders})

@app.route('/orders.html')
def orders_admin():
    return render_template('orders.html')

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
mail = Mail(app)
migrate = Migrate(app, db)

from backend.models import User

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

# Create a simple model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

# Create all tables
with app.app_context():
    db.create_all()

# Add a test route
@app.route('/')
def home():
    return render_template('viora.html')

# Explicit route for viora page (some links point to /viora.html)
@app.route('/viora.html')
def viora_page():
    return render_template('viora.html')

@app.route('/men.html')
def men():
    return render_template('men.html')

@app.route('/women.html')
def women():
    return render_template('women.html')

@app.route('/children.html')
def children():
    return render_template('children.html')

@app.route('/cart.html')
def cart():
    return render_template('cart.html')

@app.route('/login.html')
def login():
    return render_template('login.html')

@app.route('/register.html', endpoint='register')
def register():
    return render_template('register.html')

@app.route('/checkout.html')
def checkout():
    return render_template('checkout.html')

@app.route('/about-us.html')
def about_us():
    return render_template('about-us.html')

@app.route('/product-details.html')
def product_details():
    return render_template('product-details.html')

@app.route('/offers.html')
def offers():
    return render_template('offers.html')

@app.route('/contact-us.html')
def contact_us():
    return render_template('contact-us.html')

@app.route('/fresh-vibes.html')
def fresh_vibes():
    return render_template('fresh-vibes.html')

if __name__ == '__main__':
    print("Starting VIORA application...")
    print(" * Environment: development")
    print(" * Debug mode: on")
    print(" * Please access the application at http://localhost:5000")
    # Initialize order tables once at startup to avoid runtime DDL locks
    try:
        init_orders_tables()
    except Exception as e:
        print(f"Warning: could not initialize order tables: {e}")
    app.run(debug=True, host='0.0.0.0', port=5000)
