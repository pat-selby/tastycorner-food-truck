import csv
import os

data = [
    ['item_id', 'name', 'description', 'price', 'category', 'image'],
    ['1', 'Classic Burger', 'Juicy beef patty with lettuce, tomato, onion, and special sauce', '12.99', 'Main Course', 'burger.png'],
    ['2', 'Caesar Salad', 'Fresh romaine lettuce with parmesan, croutons, and Caesar dressing', '10.99', 'Salads', ''],
    ['3', 'Margherita Pizza', 'Classic pizza with tomato sauce, mozzarella, and basil', '14.99', 'Main Course', 'pizza.png'],
    ['4', 'Crispy Fried Chicken', 'Golden crispy fried chicken, juicy and tender', '13.99', 'Main Course', 'chicken.png'],
    ['5', 'Fish & Chips', 'Beer-battered fish with crispy fries', '13.99', 'Main Course', ''],
    ['6', 'Chocolate Lava Cake', 'Rich chocolate lava cake with a molten center', '8.99', 'Desserts', 'cake.png']
]

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

with open('data/menu.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(data)

print("Menu updated successfully.")
