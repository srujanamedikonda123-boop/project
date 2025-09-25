import mysql.connector
from datetime import date

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="srujana@",
    database="restaurant_db"
)
cursor = conn.cursor()

def admin_login():
    global cursor
    username = input("Enter admin username: ")
    password = input("Enter admin password: ")
    cursor.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (username, password))
    admin = cursor.fetchone()
    if admin:
        print("\nAdmin login successful!\n")
        admin_menu()
    else:
        print("Invalid username/password!")

def admin_menu():
    while True:
        print("\n--- Admin Menu ---")
        print("1. Add Menu Item")
        print("2. Modify Menu Item")
        print("3. Delete Menu Item")
        print("4. View All Orders")
        print("5. Show Day-wise Profit")
        print("6. Logout")
        choice = input("Enter choice: ")
        if choice == '1':
            add_menu_item()
        elif choice == '2':
            modify_menu_item()
        elif choice == '3':
            delete_menu_item()
        elif choice == '4':
            view_all_orders()
        elif choice == '5':
            show_day_profit()
        elif choice == '6':
            break
        else:
            print("Invalid choice!")

def user_login():
    global cursor
    name = input("Enter your Name: ")
    mobile = input("Enter your Mobile No: ")
    cursor.execute("SELECT * FROM users WHERE name=%s AND mobile=%s", (name, mobile))
    user = cursor.fetchone()
    if not user:
        cursor.execute("INSERT INTO users (name, mobile) VALUES (%s, %s)", (name, mobile))
        conn.commit()
        cursor.execute("SELECT * FROM users WHERE name=%s AND mobile=%s", (name, mobile))
        user = cursor.fetchone()
        print("\nNew user created!\n")
    print(f"Welcome {name}!\n")
    user_menu(user[0])

def user_menu(user_id):
    while True:
        print("\n--- User Menu ---")
        print("1. View Menu")
        print("2. Add Items to Cart")
        print("3. Modify Cart")
        print("4. Generate Bill")
        print("5. Logout")
        choice = input("Enter choice: ")
        if choice == '1':
            view_menu()
        elif choice == '2':
            add_to_cart(user_id)
        elif choice == '3':
            modify_cart(user_id)
        elif choice == '4':
            generate_bill(user_id)
        elif choice == '5':
            break
        else:
            print("Invalid choice!")

def add_menu_item():
    global cursor
    name = input("Item Name: ")
    category = input("Category (Veg/Non-Veg/Starter/Biryani/Drinks): ")
    price = float(input("Price: "))
    cursor.execute("INSERT INTO menu (name, category, price) VALUES (%s, %s, %s)", (name, category, price))
    conn.commit()
    print("Item added successfully!")

def modify_menu_item():
    global cursor
    item_id = int(input("Enter Item ID to modify: "))
    name = input("New Name: ")
    category = input("New Category: ")
    price = float(input("New Price: "))
    cursor.execute("UPDATE menu SET name=%s, category=%s, price=%s WHERE item_id=%s", (name, category, price, item_id))
    conn.commit()
    print("Item modified successfully!")

def delete_menu_item():
    global cursor
    item_id = int(input("Enter Item ID to delete: "))
    cursor.execute("DELETE FROM menu WHERE item_id=%s", (item_id,))
    conn.commit()
    print("Item deleted successfully!")

def view_all_orders():
    global cursor
    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()
    print("\n--- All Orders ---")
    for order in orders:
        print(order)

def show_day_profit():
    global cursor
    today = date.today()
    cursor.execute("SELECT SUM(total) FROM orders WHERE order_date=%s", (today,))
    profit = cursor.fetchone()[0]
    print(f"Today's Profit: ₹{profit if profit else 0}")

def view_menu():
    global cursor
    cursor.execute("SELECT * FROM menu")
    menu = cursor.fetchall()
    print("\n--- Menu ---")
    for item in menu:
        print(f"{item[0]}. {item[1]} ({item[2]}) - ₹{item[3]}")

def add_to_cart(user_id):
    global cursor
    view_menu()
    item_id = int(input("Enter Item ID to add to cart: "))
    quantity = int(input("Quantity: "))
    cursor.execute("INSERT INTO cart (user_id, item_id, quantity) VALUES (%s, %s, %s)", (user_id, item_id, quantity))
    conn.commit()
    print("Item added to cart!")

def modify_cart(user_id):
    global cursor
    cursor.execute("SELECT cart_id, item_id, quantity FROM cart WHERE user_id=%s", (user_id,))
    cart = cursor.fetchall()
    for c in cart:
        print(f"Cart ID: {c[0]}, Item ID: {c[1]}, Quantity: {c[2]}")
    cart_id = int(input("Enter Cart ID to modify: "))
    new_qty = int(input("Enter new quantity (0 to delete): "))
    if new_qty == 0:
        cursor.execute("DELETE FROM cart WHERE cart_id=%s", (cart_id,))
    else:
        cursor.execute("UPDATE cart SET quantity=%s WHERE cart_id=%s", (new_qty, cart_id))
    conn.commit()
    print("Cart updated!")

def generate_bill(user_id):
    global cursor
    cursor.execute("""
        SELECT menu.item_id, menu.name, menu.price, cart.quantity, (menu.price*cart.quantity) as total
        FROM cart JOIN menu ON cart.item_id=menu.item_id
        WHERE cart.user_id=%s
    """, (user_id,))
    items = cursor.fetchall()
    total_amount = 0
    print("\n--- Bill ---")
    for item in items:
        print(f"{item[1]} x{item[3]} = ₹{item[4]}")
        total_amount += item[4]
    print(f"Total Amount: ₹{total_amount}")
    today = date.today()
    for item in items:
        cursor.execute("INSERT INTO orders (item_id, quantity, total, order_date) VALUES (%s, %s, %s, %s)",
                       (item[0], item[3], item[4], today))
    cursor.execute("DELETE FROM cart WHERE user_id=%s", (user_id,))
    conn.commit()
    print("Order placed successfully!")

def main():
    while True:
        print("\n--- Restaurant Management System ---")
        print("1. Admin Login")
        print("2. User Login")
        print("3. Exit")
        choice = input("Enter choice: ")
        if choice == '1':
            admin_login()
        elif choice == '2':
            user_login()
        elif choice == '3':
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()
