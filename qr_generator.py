"""
QR Code Generator for Smart Ordering System
Generates QR codes pointing to the live PythonAnywhere website
"""
import qrcode
import os


class QRCodeGenerator:
    """Generate QR codes linking to the live ordering website"""

    def __init__(self, output_folder="data/qr_codes", base_url="https://bejjankiharshini.pythonanywhere.com"):
        self.output_folder = output_folder
        self.base_url = base_url
        os.makedirs(output_folder, exist_ok=True)

    def generate_menu_qr(self, filename="menu_qr.png"):
        """Generate one QR code that links to the main menu page"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(self.base_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        filepath = os.path.join(self.output_folder, filename)
        img.save(filepath)

        print(f"[SUCCESS] Menu QR code saved: {filepath}")
        print(f"[INFO] Scan this QR to open: {self.base_url}")
        return filepath

    def generate_item_qr(self, item_name, item_id, filename=None):
        """Generate QR code for a specific menu item"""
        if filename is None:
            filename = f"item_{item_id}_qr.png"

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        link = f"{self.base_url}?item={item_id}"
        qr.add_data(link)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        filepath = os.path.join(self.output_folder, filename)
        img.save(filepath)

        print(f"[SUCCESS] QR code for {item_name}: {filepath}")
        return filepath

    def generate_all_menu_qr(self, items):
        """Generate QR codes for all menu items plus one main menu QR"""
        qr_codes = []

        # Main menu QR
        main_qr = self.generate_menu_qr()
        qr_codes.append({
            'type': 'menu',
            'name': 'Main Menu',
            'qr_file': main_qr,
            'link': self.base_url
        })

        # Individual item QRs
        for item in items:
            item_id = item.get('item_id', item.get('id', ''))
            item_name = item.get('name', 'Unknown')
            safe_name = item_name.replace(' ', '_').replace('(', '').replace(')', '').lower()
            filename = f"qr_{safe_name}.png"

            try:
                filepath = self.generate_item_qr(item_name, item_id, filename)
                qr_codes.append({
                    'type': 'item',
                    'name': item_name,
                    'item_id': item_id,
                    'qr_file': filepath,
                    'link': f"{self.base_url}?item={item_id}"
                })
            except Exception as e:
                print(f"[ERROR] Could not generate QR for {item_name}: {e}")

        return qr_codes

    def set_base_url(self, new_url):
        """Update the base URL"""
        self.base_url = new_url
        print(f"[INFO] Base URL updated to: {new_url}")
