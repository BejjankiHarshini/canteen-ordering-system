"""
Final Setup Script - Run this once to populate your database with menu items
Run it from PythonAnywhere Bash console:
    cd /home/BejjankiHarshini
    python final_setup.py
"""
import sys
import os
sys.path.insert(0, '/home/BejjankiHarshini')

from database.db_manager import Database

def setup_database():
    print("=" * 50)
    print("  Smart Ordering System - Database Setup")
    print("=" * 50)

    db = Database()
    db.initialize_database()

    # Sample canteen menu items
    menu_items = [
        # Breakfast
        {"item_id": "B001", "name": "Idli (2 pieces)", "description": "Soft steamed rice cakes with sambar and chutney", "price": 20.0, "category": "Breakfast", "available": True},
        {"item_id": "B002", "name": "Dosa", "description": "Crispy rice crepe with sambar and chutney", "price": 25.0, "category": "Breakfast", "available": True},
        {"item_id": "B003", "name": "Poha", "description": "Flattened rice with vegetables and spices", "price": 20.0, "category": "Breakfast", "available": True},
        {"item_id": "B004", "name": "Upma", "description": "Semolina cooked with vegetables", "price": 20.0, "category": "Breakfast", "available": True},
        {"item_id": "B005", "name": "Bread Omelette", "description": "Egg omelette with toasted bread", "price": 30.0, "category": "Breakfast", "available": True},

        # Lunch
        {"item_id": "L001", "name": "Veg Rice Plate", "description": "Rice with dal, sabzi, and papad", "price": 50.0, "category": "Lunch", "available": True},
        {"item_id": "L002", "name": "Chicken Rice Plate", "description": "Rice with chicken curry and salad", "price": 70.0, "category": "Lunch", "available": True},
        {"item_id": "L003", "name": "Chapati (3 pieces)", "description": "Whole wheat flatbread with dal", "price": 30.0, "category": "Lunch", "available": True},
        {"item_id": "L004", "name": "Pulao", "description": "Fragrant vegetable rice", "price": 45.0, "category": "Lunch", "available": True},
        {"item_id": "L005", "name": "Sambar Rice", "description": "Rice mixed with sambar and ghee", "price": 40.0, "category": "Lunch", "available": True},

        # Snacks
        {"item_id": "S001", "name": "Samosa (2 pieces)", "description": "Crispy pastry with spiced potato filling", "price": 15.0, "category": "Snacks", "available": True},
        {"item_id": "S002", "name": "Vada Pav", "description": "Spicy potato fritter in a bun", "price": 15.0, "category": "Snacks", "available": True},
        {"item_id": "S003", "name": "Sandwich", "description": "Toasted vegetable sandwich", "price": 25.0, "category": "Snacks", "available": True},
        {"item_id": "S004", "name": "Pakora", "description": "Crispy vegetable fritters", "price": 20.0, "category": "Snacks", "available": True},
        {"item_id": "S005", "name": "Noodles", "description": "Stir-fried vegetable noodles", "price": 30.0, "category": "Snacks", "available": True},

        # Beverages
        {"item_id": "D001", "name": "Tea", "description": "Hot masala chai", "price": 10.0, "category": "Beverages", "available": True},
        {"item_id": "D002", "name": "Coffee", "description": "Hot filter coffee", "price": 15.0, "category": "Beverages", "available": True},
        {"item_id": "D003", "name": "Cold Drink", "description": "Chilled soft drink (250ml)", "price": 20.0, "category": "Beverages", "available": True},
        {"item_id": "D004", "name": "Lassi", "description": "Sweet or salted buttermilk", "price": 25.0, "category": "Beverages", "available": True},
        {"item_id": "D005", "name": "Juice", "description": "Fresh fruit juice", "price": 30.0, "category": "Beverages", "available": True},
    ]

    # Save each item
    success_count = 0
    for item_data in menu_items:
        class MenuItem:
            pass

        item = MenuItem()
        item.item_id = item_data["item_id"]
        item.name = item_data["name"]
        item.description = item_data["description"]
        item.price = item_data["price"]
        item.category = item_data["category"]
        item.available = item_data["available"]

        result = db.save_menu_item(item)
        if result:
            success_count += 1
            print(f"  [OK] Added: {item.name} - Rs.{item.price}")
        else:
            print(f"  [SKIP] Already exists: {item.name}")

    # Add default admin
    db.add_admin("ADMIN001", "admin", "admin123", "admin@canteen.com")

    print()
    print(f"[SUCCESS] Setup complete! {success_count} items added.")
    print(f"[INFO] Total items in database: {len(db.get_all_menu_items())}")
    print()
    print("Your website is ready at:")
    print("https://bejjankiharshini.pythonanywhere.com")
    print("=" * 50)

if __name__ == "__main__":
    setup_database()
