import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

class Database:
    """SQLite database manager"""
    
    def __init__(self, db_path="data/ordering_system.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.connection = None
    
    @contextmanager
    def get_connection(self):
        """Get database connection"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            yield conn
            conn.commit()
        except sqlite3.Error as e:
            print(f"[ERROR] Database error: {e}")
            if conn:
                conn.rollback()
        finally:
            if conn:
                conn.close()
    
    def initialize_database(self):
        """Initialize database tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Menu items table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS menu_items (
                    item_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    price REAL NOT NULL,
                    category TEXT,
                    available BOOLEAN DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Students table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    student_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT,
                    class TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Orders table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    student_id TEXT NOT NULL,
                    token_number TEXT UNIQUE,
                    status TEXT DEFAULT 'pending',
                    total_price REAL DEFAULT 0,
                    payment_method TEXT DEFAULT 'Cash on Delivery',
                    payment_status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students(student_id)
                )
            ''')
            
            # Order items table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id TEXT NOT NULL,
                    item_id TEXT NOT NULL,
                    item_name TEXT NOT NULL,
                    price REAL NOT NULL,
                    quantity INTEGER DEFAULT 1,
                    FOREIGN KEY (order_id) REFERENCES orders(order_id),
                    FOREIGN KEY (item_id) REFERENCES menu_items(item_id)
                )
            ''')
            
            # Admin users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS admin_users (
                    admin_id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    email TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            print("[SUCCESS] Database initialized successfully")
    
    # Menu Item Operations
    def save_menu_item(self, item):
        """Save menu item to database"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO menu_items (item_id, name, description, price, category, available)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (item.item_id, item.name, item.description, item.price, item.category, item.available))
                return True
            except sqlite3.IntegrityError:
                print(f"[WARNING] Item {item.item_id} already exists")
                return False
    
    def get_menu_item(self, item_id):
        """Get menu item by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM menu_items WHERE item_id = ?', (item_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
    
    def get_all_menu_items(self):
        """Get all menu items"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM menu_items ORDER BY category, name')
            return [dict(row) for row in cursor.fetchall()]
    
    def get_items_by_category(self, category):
        """Get items by category"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM menu_items WHERE category = ? ORDER BY name', (category,))
            return [dict(row) for row in cursor.fetchall()]
    
    def update_menu_item(self, item):
        """Update menu item"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE menu_items 
                SET name=?, description=?, price=?, category=?, available=?
                WHERE item_id=?
            ''', (item.name, item.description, item.price, item.category, item.available, item.item_id))
            return cursor.rowcount > 0
    
    def delete_menu_item(self, item_id):
        """Delete menu item"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM menu_items WHERE item_id = ?', (item_id,))
            return cursor.rowcount > 0
    
    # Order Operations
    def save_order(self, order):
        """Save order to database"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                # Save order with payment and token information
                cursor.execute('''
                    INSERT INTO orders (order_id, student_id, token_number, status, total_price, payment_method, payment_status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (order.order_id, order.student_id, order.token_number, order.status, 
                      order.total_price, order.payment_method, order.payment_status))
                
                # Save order items
                for item in order.items:
                    cursor.execute('''
                        INSERT INTO order_items (order_id, item_id, item_name, price, quantity)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (order.order_id, item['item_id'], item['name'], item['price'], item['quantity']))
                
                conn.commit()
                return True
            except sqlite3.Error as e:
                print(f"[ERROR] Error saving order: {e}")
                return False
    
    def get_order_status(self, order_id):
        """Get order status"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT status FROM orders WHERE order_id = ?', (order_id,))
            row = cursor.fetchone()
            return row['status'] if row else None
    
    def update_order_status(self, order_id, new_status):
        """Update order status"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE orders 
                SET status=?, updated_at=CURRENT_TIMESTAMP
                WHERE order_id=?
            ''', (new_status, order_id))
            return cursor.rowcount > 0
    
    def update_order_payment(self, order_id, payment_method, token_number, payment_status):
        """Update order with payment method, token, and payment status"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE orders 
                SET payment_method=?, token_number=?, payment_status=?, updated_at=CURRENT_TIMESTAMP
                WHERE order_id=?
            ''', (payment_method, token_number, payment_status, order_id))
            return cursor.rowcount > 0
    
    def get_student_orders(self, student_id):
        """Get all orders for a student"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM orders WHERE student_id = ? ORDER BY created_at DESC
            ''', (student_id,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_all_orders(self):
        """Get all orders"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM orders ORDER BY created_at DESC')
            return [dict(row) for row in cursor.fetchall()]
    
    def get_order_details(self, order_id):
        """Get complete order details including items"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM orders WHERE order_id = ?', (order_id,))
                order_row = cursor.fetchone()
                
                if not order_row:
                    return None
                
                order = dict(order_row)
                
                cursor.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,))
                order['items'] = [dict(row) for row in cursor.fetchall()]
                
                return order
        except Exception as e:
            print(f"[ERROR] Error getting order details: {e}")
            return None
    
    # Student Operations
    def save_student(self, student_id, name, email, class_name):
        """Save student to database"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO students (student_id, name, email, class)
                    VALUES (?, ?, ?, ?)
                ''', (student_id, name, email, class_name))
                return True
            except sqlite3.IntegrityError:
                return False
    
    def get_student(self, student_id):
        """Get student details"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM students WHERE student_id = ?', (student_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all_students(self):
        """Get all students"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM students ORDER BY name')
            return [dict(row) for row in cursor.fetchall()]
    
    # Admin Operations
    def add_admin(self, admin_id, username, password, email):
        """Add admin user"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute('''
                    INSERT INTO admin_users (admin_id, username, password, email)
                    VALUES (?, ?, ?, ?)
                ''', (admin_id, username, password, email))
                return True
            except sqlite3.IntegrityError:
                return False
    
    def verify_admin(self, username, password):
        """Verify admin credentials"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM admin_users WHERE username=? AND password=?
            ''', (username, password))
            return cursor.fetchone() is not None
    
    # Utility Methods
    def generate_order_id(self):
        """Generate unique order ID"""
        from datetime import datetime
        import random
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_suffix = random.randint(1000, 9999)
        return f"ORD_{timestamp}_{random_suffix}"
    
    def get_statistics(self):
        """Get system statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) as count FROM menu_items')
            menu_count = cursor.fetchone()['count']
            
            cursor.execute('SELECT COUNT(*) as count FROM orders')
            order_count = cursor.fetchone()['count']
            
            cursor.execute('SELECT COUNT(*) as count FROM students')
            student_count = cursor.fetchone()['count']
            
            cursor.execute('SELECT SUM(total_price) as total FROM orders')
            total_revenue = cursor.fetchone()['total'] or 0
            
            return {
                'menu_items': menu_count,
                'total_orders': order_count,
                'total_students': student_count,
                'total_revenue': total_revenue
            }
