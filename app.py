"""
Flask Web Server for QR-based Menu Ordering System
FIXED VERSION - For PythonAnywhere deployment
"""

import os
import sys
from datetime import datetime

# Tell Python where to look for your files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from flask import Flask, render_template, request, jsonify, session, send_from_directory

# ---- IMPORTS ----
try:
    from database.db_manager import Database
    print("[SUCCESS] Database imported")
except ImportError as e:
    print(f"[ERROR] Could not import Database: {e}")
    raise

try:
    from order_system import OrderManager, MenuManager
    print("[SUCCESS] order_system imported")
except ImportError as e:
    print(f"[ERROR] Could not import order_system: {e}")
    raise

try:
    from qr_generator import QRCodeGenerator
    print("[SUCCESS] QRCodeGenerator imported")
except ImportError as e:
    print(f"[WARNING] Could not import QRCodeGenerator: {e}")
    # Not critical, app will still run

# ---- TOKEN GENERATOR (built-in, no separate file needed) ----
class TokenGenerator:
    """Generates simple token numbers for orders"""
    def __init__(self, db_manager):
        self.db = db_manager
        self.counter = 1

    def generate_token(self):
        """Returns (token_number, serial_number)"""
        try:
            # Try to get count from database to keep tokens unique
            orders = self.db.get_all_orders() if hasattr(self.db, 'get_all_orders') else []
            serial = len(orders) + 1 if orders else self.counter
        except:
            serial = self.counter

        self.counter += 1
        token = f"TKN{serial:04d}"  # e.g. TKN0001, TKN0002
        return token, serial


# ---- CREATE THE APP (only once!) ----
app = Flask(__name__)
app.secret_key = 'smart_ordering_system_secret_2026'

# ---- CONFIGURE PATHS ----
DATA_FOLDER = os.path.join(BASE_DIR, "data")
IMAGES_FOLDER = os.path.join(BASE_DIR, "static")
QR_FOLDER = os.path.join(DATA_FOLDER, "qr_codes")
MENU_IMAGE_PATH = os.path.join(BASE_DIR, "static", "menu.jpeg")

# Ensure folders exist
os.makedirs(QR_FOLDER, exist_ok=True)
os.makedirs(os.path.join(DATA_FOLDER, "images"), exist_ok=True)

# ---- YOUR LIVE URL ----
server_url = "https://bejjankiharshini.pythonanywhere.com"
print(f"[INFO] Server URL: {server_url}")

# ---- INITIALIZE DATABASE ----
try:
    db_manager = Database()
    db_manager.initialize_database()
    items_check = db_manager.get_all_menu_items()
    print(f"[INFO] Database ready with {len(items_check)} menu items")
    if len(items_check) == 0:
        print("[WARNING] Database is empty! Run: python final_setup.py")
except Exception as e:
    print(f"[CRITICAL] Database initialization failed: {e}")
    raise

# ---- INITIALIZE TOKEN GENERATOR ----
token_generator = TokenGenerator(db_manager)

# ---- IN-MEMORY ORDER LIST ----
all_orders = []


# ========== ROUTES ==========

@app.route('/')
def index():
    """Home page with menu and ordering interface"""
    try:
        items = db_manager.get_all_menu_items()
        print(f"[DEBUG] Total items loaded: {len(items)}")

        # Group by category
        categories = {}
        for item in items:
            cat = item.get('category', 'Other')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(item)

        menu_image_exists = os.path.exists(MENU_IMAGE_PATH)
        menu_image_url = "/static/menu.jpeg" if menu_image_exists else None

        if 'cart' not in session:
            session['cart'] = {}

        return render_template('menu.html',
                               categories=categories,
                               menu_image_exists=menu_image_exists,
                               menu_image_url=menu_image_url,
                               total_items=len(items))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"<h2>Error loading menu: {str(e)}</h2><p>Check your error log on PythonAnywhere.</p>", 500


@app.route('/data/<path:filepath>')
def serve_data(filepath):
    """Serve files from data folder"""
    try:
        return send_from_directory(DATA_FOLDER, filepath)
    except Exception:
        return jsonify({"error": "File not found"}), 404


@app.route('/api/menu')
def api_menu():
    """API endpoint to get menu items as JSON"""
    try:
        items = db_manager.get_all_menu_items()
        categories = {}
        for item in items:
            cat = item.get('category', 'Other')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(item)

        return jsonify({"success": True, "categories": categories, "total_items": len(items)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/add-to-cart', methods=['POST'])
def add_to_cart():
    """Add item to shopping cart"""
    try:
        data = request.json
        item_id = str(data.get('item_id'))
        item_name = data.get('name')
        item_price = float(data.get('price'))

        if 'cart' not in session:
            session['cart'] = {}

        if item_id in session['cart']:
            session['cart'][item_id]['qty'] += 1
        else:
            session['cart'][item_id] = {'name': item_name, 'price': item_price, 'qty': 1}

        session.modified = True
        return jsonify({"success": True, "message": f"Added {item_name} to cart", "cart_size": len(session['cart'])})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route('/api/remove-from-cart', methods=['POST'])
def remove_from_cart():
    """Remove item from shopping cart"""
    try:
        data = request.json
        item_id = str(data.get('item_id'))

        if 'cart' in session and item_id in session['cart']:
            del session['cart'][item_id]
            session.modified = True

        return jsonify({"success": True, "message": "Item removed from cart"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route('/api/get-cart')
def get_cart():
    """Get current cart contents and total"""
    try:
        cart = session.get('cart', {})
        total = sum(item['price'] * item['qty'] for item in cart.values())
        return jsonify({"success": True, "cart": cart, "total": total, "item_count": len(cart)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@app.route('/api/checkout', methods=['POST'])
def checkout():
    """Process checkout and create order"""
    try:
        data = request.json
        student_id = data.get('student_id', 'ONLINE')
        payment_method = data.get('payment_method', 'Cash on Delivery')
        cart = session.get('cart', {})

        if not cart:
            return jsonify({"success": False, "error": "Cart is empty"}), 400

        total_price = sum(item['price'] * item['qty'] for item in cart.values())
        order_id = db_manager.generate_order_id()
        token_number, serial_number = token_generator.generate_token()

        class Order:
            pass

        order = Order()
        order.order_id = order_id
        order.student_id = student_id
        order.token_number = token_number
        order.status = 'Pending'
        order.total_price = total_price
        order.payment_method = payment_method
        order.payment_status = 'Pending'
        order.items = []

        for item_id, item in cart.items():
            order.items.append({
                'item_id': item_id,
                'name': item['name'],
                'price': item['price'],
                'quantity': item['qty']
            })

        db_manager.save_order(order)
        all_orders.append(order)

        session['cart'] = {}
        session.modified = True

        return jsonify({
            "success": True,
            "order_id": order_id,
            "token_number": token_number,
            "serial_number": serial_number,
            "message": f"Your Order is Placed!\nYour Token Number is: {token_number}",
            "total": total_price
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/receipt/<order_id>')
def receipt(order_id):
    """Display order receipt"""
    try:
        order = db_manager.get_order_details(order_id)

        if not order:
            return render_template('error.html', error="Order not found."), 404

        items = order.get('items', [])
        clean_items = []
        for item in items:
            clean_items.append({
                'item_name': item.get('item_name', item.get('name', '')),
                'price': float(item.get('price', 0)),
                'quantity': int(item.get('quantity', item.get('qty', 1)))
            })

        total_amount = order.get('total_price', 0)
        if not total_amount and clean_items:
            total_amount = sum(i['price'] * i['quantity'] for i in clean_items)

        timestamp = order.get('created_at', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        return render_template('receipt.html',
                               order_id=order_id,
                               student_id=order.get('student_id', 'N/A'),
                               token_number=order.get('token_number', 'N/A'),
                               timestamp=timestamp,
                               payment_method=order.get('payment_method', 'Cash on Delivery'),
                               items=clean_items,
                               total_amount=total_amount)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return render_template('error.html', error=f"Error loading receipt: {str(e)}"), 500


@app.route('/api/clear-cart', methods=['POST'])
def clear_cart():
    """Clear shopping cart"""
    try:
        session['cart'] = {}
        session.modified = True
        return jsonify({"success": True, "message": "Cart cleared"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


# ---- ERROR HANDLERS ----
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Page not found"}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Server error"}), 500


# ---- ONLY runs locally, PythonAnywhere ignores this ----
if __name__ == '__main__':
    app.run(debug=True, port=5000)
