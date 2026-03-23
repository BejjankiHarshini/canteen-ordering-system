"""
Order System - OrderManager and MenuManager classes
"""
from datetime import datetime
import random


class MenuManager:
    """Manages menu items"""

    def __init__(self, db_manager):
        self.db = db_manager

    def get_all_items(self):
        return self.db.get_all_menu_items()

    def get_item(self, item_id):
        return self.db.get_menu_item(item_id)

    def get_items_by_category(self, category):
        return self.db.get_items_by_category(category)

    def get_categories(self):
        items = self.db.get_all_menu_items()
        categories = list(set(item.get('category', 'Other') for item in items))
        return sorted(categories)


class OrderManager:
    """Manages orders"""

    def __init__(self, db_manager):
        self.db = db_manager

    def create_order(self, student_id, cart, payment_method='Cash on Delivery'):
        """Create a new order from cart"""
        order_id = self.db.generate_order_id()
        total_price = sum(item['price'] * item['qty'] for item in cart.values())

        class Order:
            pass

        order = Order()
        order.order_id = order_id
        order.student_id = student_id
        order.token_number = f"TKN{random.randint(1000,9999)}"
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

        self.db.save_order(order)
        return order

    def get_order(self, order_id):
        return self.db.get_order_details(order_id)

    def get_all_orders(self):
        return self.db.get_all_orders()

    def update_status(self, order_id, status):
        return self.db.update_order_status(order_id, status)
