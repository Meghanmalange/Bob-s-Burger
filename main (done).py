import pyodbc


def connect_database():
    connection = pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=J25136;"
        "DATABASE=BobsBurgers;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return connection


def view_menu(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM restaurant.MENU")
    print("\nRESTAURANT MENU")
    for row in cursor.fetchall():
        print(row)
    cursor.close()


def view_customers(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM restaurant.CUSTOMER")
    print("\nCUSTOMERS")
    for row in cursor.fetchall():
        print(row)
    cursor.close()


def view_employees(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM restaurant.EMPLOYEE")
    print("\nEMPLOYEES")
    for row in cursor.fetchall():
        print(row)
    cursor.close()


def add_customer(conn):
    first_name = input("Enter first name: ").strip()
    last_name = input("Enter last name: ").strip()
    if not first_name or not last_name:
        print("Please enter both names.")
        return

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO restaurant.CUSTOMER (first_name, last_name) VALUES (?, ?)",
        (first_name, last_name)
    )
    conn.commit()
    cursor.close()
    print("Customer added successfully!")


def add_menu_item(conn):
    dish = input("Enter dish name: ").strip()
    description = input("Enter description: ").strip()
    allergens = input("Enter allergen information: ").strip()
    try:
        price = float(input("Enter price: "))
        if price < 0:
            print("Price cannot be negative.")
            return
    except ValueError:
        print("Invalid price.")
        return

    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO restaurant.MENU
        (dishName, description, price, allergenInfo)
        VALUES (?, ?, ?, ?)""",
        (dish, description, price, allergens)
    )
    conn.commit()
    cursor.close()
    print("Menu item added successfully!")


def update_price(conn):
    view_menu(conn)
    try:
        menu_id = int(input("Enter menu ID: "))
        price = float(input("Enter new price: "))
        if price < 0:
            print("Price cannot be negative.")
            return
    except ValueError:
        print("Invalid input.")
        return

    cursor = conn.cursor()
    cursor.execute(
        "UPDATE restaurant.MENU SET price = ? WHERE menu_id = ?",
        (price, menu_id)
    )
    conn.commit()
    if cursor.rowcount > 0:
        print("Price updated successfully!")
    else:
        print("Menu item not found.")
    cursor.close()


def delete_menu_item(conn):
    view_menu(conn)
    try:
        menu_id = int(input("Enter menu ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return

    cursor = conn.cursor()
    try:
        cursor.execute(
            "DELETE FROM restaurant.MENU WHERE menu_id = ?",
            (menu_id,)
        )
        conn.commit()
        if cursor.rowcount > 0:
            print("Menu item deleted successfully!")
        else:
            print("Menu item not found.")
    except pyodbc.IntegrityError:
        conn.rollback()
        print("Cannot delete this item because it is used in an order.")
    finally:
        cursor.close()


def main():
    conn = None
    try:
        conn = connect_database()
        print("Connected to Bob's Burgers successfully!")

        while True:
            print("\nBOB'S BURGERS")
            print("1. View Menu")
            print("2. View Customers")
            print("3. View Employees")
            print("4. Add Customer")
            print("5. Add Menu Item")
            print("6. Update Menu Price")
            print("7. Delete Menu Item")
            print("8. Exit")
            choice = input("Choose an option: ").strip()

            try:
                if choice == "1":
                    view_menu(conn)
                elif choice == "2":
                    view_customers(conn)
                elif choice == "3":
                    view_employees(conn)
                elif choice == "4":
                    add_customer(conn)
                elif choice == "5":
                    add_menu_item(conn)
                elif choice == "6":
                    update_price(conn)
                elif choice == "7":
                    delete_menu_item(conn)
                elif choice == "8":
                    print("Thank you for using Bob's Burgers!")
                    break
                else:
                    print("Invalid choice.")
            except pyodbc.Error as error:
                conn.rollback()
                print("Database error:", error)

    except pyodbc.Error as error:
        print("Connection failed:", error)
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    main()
