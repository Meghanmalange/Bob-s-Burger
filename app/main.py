import argparse
import sys
from contextlib import closing
from decimal import Decimal, InvalidOperation

try:
    import pyodbc
except ImportError:
    pyodbc = None


DRIVER = "ODBC Driver 18 for SQL Server"
CENT = Decimal("0.01")
MAX_PRICE = Decimal("99999999.99")


def connect_database(server="localhost"):
    # Keep a named instance or host/port together as one ODBC value.
    server_value = server.replace("}", "}}")
    return pyodbc.connect(
        f"Driver={{{DRIVER}}};"
        f"Server={{{server_value}}};"
        "Database=BobsBurgers;"
        "Trusted_Connection=Yes;"
        "TrustServerCertificate=Yes;",
        timeout=5,
        autocommit=False,
    )


def display_records(conn, title, query, headings, money_columns=()):
    with closing(conn.cursor()) as cursor:
        rows = cursor.execute(query).fetchall()
    conn.commit()

    print(f"\n{title}")
    if not rows:
        print("No records found.")
        return

    # Format the fetched SQL rows before calculating column widths.
    formatted_rows = [
        [
            "" if value is None else f"${value:,.2f}" if index in money_columns else str(value)
            for index, value in enumerate(row)
        ]
        for row in rows
    ]
    widths = [max(map(len, column)) for column in zip(headings, *formatted_rows)]
    print(" | ".join(label.ljust(width) for label, width in zip(headings, widths)))
    print("-+-".join("-" * width for width in widths))
    for row in formatted_rows:
        print(" | ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip())


def view_menu(conn):
    display_records(
        conn,
        "Restaurant Menu",
        """SELECT menu_id, dishName, description, price, allergenInfo
           FROM restaurant.MENU ORDER BY menu_id""",
        ("ID", "Dish", "Description", "Price", "Allergens"),
        money_columns=(3,),
    )


def view_customers(conn):
    display_records(
        conn,
        "Customers",
        """SELECT customer_id, first_name, last_name
           FROM restaurant.CUSTOMER ORDER BY customer_id""",
        ("ID", "First name", "Last name"),
    )


def view_employees(conn):
    display_records(
        conn,
        "Employees",
        """SELECT employee_id, employee_name, phone_number, job_class
           FROM restaurant.EMPLOYEE ORDER BY employee_id""",
        ("ID", "Employee", "Phone", "Job class"),
    )


def read_text(label, max_length, required=True):
    value = input(f"{label}: ").strip()
    if required and not value:
        raise ValueError(f"{label} is required.")
    if len(value) > max_length:
        raise ValueError(f"{label} must be {max_length} characters or fewer.")
    return value or None


def read_price(label):
    try:
        price = Decimal(input(f"{label}: ").strip())
    except InvalidOperation:
        raise ValueError("Enter a valid price, such as 8.99.") from None

    if not price.is_finite() or not 0 <= price <= MAX_PRICE:
        raise ValueError("Price must be between 0.00 and 99999999.99.")
    cents = price.quantize(CENT)
    if cents != price:
        raise ValueError("Enter a price in whole cents, such as 8.99.")
    return abs(cents)  # Store negative zero as 0.00.


def read_menu_id(label):
    try:
        menu_id = int(input(f"{label}: ").strip())
    except ValueError:
        menu_id = 0
    if not 1 <= menu_id <= 2_147_483_647:
        raise ValueError("Enter a positive menu ID in the SQL Server INT range.")
    return menu_id


def change_record(conn, query, *parameters):
    """Run one parameterized write and return its OUTPUT row after commit."""
    with closing(conn.cursor()) as cursor:
        cursor.execute(query, *parameters)
        changed = cursor.fetchone()
        # Consume remaining results so deferred SQL errors surface before commit.
        while cursor.nextset():
            pass
    conn.commit()
    return changed


def add_customer(conn):
    first_name = read_text("First name", 50)
    last_name = read_text("Last name", 50)
    added = change_record(
        conn,
        """INSERT INTO restaurant.CUSTOMER (first_name, last_name)
           OUTPUT INSERTED.customer_id VALUES (?, ?)""",
        first_name, last_name,
    )
    print(f"Customer {added[0]} added.")


def add_menu_item(conn):
    dish = read_text("Dish name", 50)
    description = read_text("Description", 255)
    allergens = read_text("Allergen information (optional)", 255, required=False)
    price = read_price("Price")
    added = change_record(
        conn,
        """INSERT INTO restaurant.MENU (dishName, description, price, allergenInfo)
           OUTPUT INSERTED.menu_id VALUES (?, ?, ?, ?)""",
        dish, description, price, allergens,
    )
    print(f"Menu item {added[0]} added.")


def update_price(conn):
    view_menu(conn)
    menu_id = read_menu_id("Menu ID")
    price = read_price("New price")
    updated = change_record(
        conn,
        """UPDATE restaurant.MENU SET price = ?
           OUTPUT INSERTED.menu_id WHERE menu_id = ?""",
        price, menu_id,
    )
    print(f"Menu item {menu_id} price updated to ${price:,.2f}." if updated else "Menu item not found.")


def delete_menu_item(conn):
    view_menu(conn)
    menu_id = read_menu_id("Menu ID to delete")
    try:
        deleted = change_record(
            conn,
            """DELETE FROM restaurant.MENU
               OUTPUT DELETED.menu_id WHERE menu_id = ?""",
            menu_id,
        )
    except pyodbc.IntegrityError as error:
        # SQL Server error 547 reports a constraint violation, here the order-item FK.
        if "(547)" not in str(error):
            raise
        conn.rollback()
        print("This menu item is used in an order and cannot be deleted.")
        return
    print(f"Menu item {menu_id} deleted." if deleted else "Menu item not found.")


def view_order_summary(conn):
    # Sum units and historical prices. Keep orders that have no line items.
    display_records(
        conn,
        "Order Summary Report",
        """
        SELECT o.order_id,
               CONCAT(c.first_name, ' ', c.last_name) AS customer_name,
               e.employee_name,
               COALESCE(SUM(CAST(oi.quantity AS BIGINT)), 0) AS item_count,
               COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS order_total
        FROM restaurant.ORDERS AS o
        JOIN restaurant.CUSTOMER AS c ON c.customer_id = o.customer_id
        JOIN restaurant.EMPLOYEE AS e ON e.employee_id = o.employee_id
        LEFT JOIN restaurant.ORDER_ITEMS AS oi ON oi.order_id = o.order_id
        GROUP BY o.order_id, c.first_name, c.last_name, e.employee_name
        ORDER BY o.order_id
        """,
        ("Order ID", "Customer", "Employee", "Items", "Total"),
        money_columns=(4,),
    )


def run_menu(conn):
    actions = [
        ("View Menu", view_menu),
        ("View Customers", view_customers),
        ("View Employees", view_employees),
        ("Add Customer", add_customer),
        ("Add Menu Item", add_menu_item),
        ("Update Menu Price", update_price),
        ("Delete Menu Item", delete_menu_item),
        ("Order Summary Report", view_order_summary),
    ]
    exit_option = len(actions) + 1

    while True:
        print("\n=== Bob's Burger ===")
        for number, (label, _) in enumerate(actions, start=1):
            print(f"{number}. {label}")
        print(f"{exit_option}. Exit")
        choice = input("Choose an option: ").strip()
        if choice == str(exit_option):
            print("Thank you for using Bob's Burger!")
            return
        if choice not in {str(number) for number in range(1, exit_option)}:
            print(f"Choose a number from 1 to {exit_option}.")
            continue

        try:
            actions[int(choice) - 1][1](conn)
        except ValueError as error:
            print(error)
        except pyodbc.Error as error:
            conn.rollback()
            print(f"Database operation failed: {error}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Bob's Burger database console")
    parser.add_argument("--server", default="localhost", help="SQL Server instance (default: localhost)")
    args = parser.parse_args()

    if pyodbc is None:
        print("Install pyodbc with python -m pip install -r app/requirements.txt.", file=sys.stderr)
        return 1

    try:
        conn = connect_database(args.server)
    except pyodbc.Error as error:
        print(f"Could not open BobsBurgers on {args.server}: {error}", file=sys.stderr)
        print(
            f"Check that {DRIVER} is installed, SQL Server is running, and your Windows "
            "account can open BobsBurgers. Run database/FinalProject.sql in SSMS if setup is needed.",
            file=sys.stderr,
        )
        return 1

    try:
        with closing(conn):
            print("Connected to BobsBurgers.")
            run_menu(conn)
    except (EOFError, KeyboardInterrupt):
        print("\nExiting Bob's Burger.")
    except pyodbc.Error as error:
        print(f"Database session ended: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
