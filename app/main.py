import argparse
import sys
from contextlib import closing

import pyodbc


def display_menu():
    print()
    print("Welcome to the Bob's Burger!")
    print("1. View Customers")
    print("2. Add New Customer")
    print("3. Update Customer")
    print("4. Delete Customer")
    print("5. View Reservations Report")
    print("6. Exit")


class RestaurantConsole:
    def __init__(self, cursor):
        self.cursor = cursor
        self.actions = {
            "1": self.view_customers,
            "2": self.add_customer,
            "3": self.update_customer,
            "4": self.delete_customer,
            "5": self.view_reservations_report,
        }

    def run(self):
        while True:
            display_menu()
            try:
                choice = input("Choose an option: ").strip()
                if choice == "6":
                    return
                action = self.actions.get(choice)
                if action is None:
                    print("Choose a number from 1 to 6.")
                    continue
                action()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            except ValueError as error:
                print(error)
            except pyodbc.Error as error:
                print(f"Database operation failed: {error}")

    def view_customers(self):
        customers = self.cursor.execute(
            "SELECT customer_id, first_name, last_name "
            "FROM restaurant.CUSTOMER ORDER BY customer_id"
        ).fetchall()
        if not customers:
            print("No customers found.")
        for customer_id, first_name, last_name in customers:
            print(f"{customer_id}: {first_name} {last_name}")

    def add_customer(self):
        inserted = self.cursor.execute(
            "INSERT INTO restaurant.CUSTOMER (first_name, last_name) "
            "OUTPUT INSERTED.customer_id VALUES (?, ?)",
            *self.read_names(),
        ).fetchall()
        customer_id = inserted[0].customer_id
        print(f"Added customer {customer_id}.")

    def update_customer(self):
        customer_id = self.read_customer_id()
        first_name, last_name = self.read_names()
        self.cursor.execute(
            "UPDATE restaurant.CUSTOMER SET first_name = ?, last_name = ? "
            "WHERE customer_id = ?",
            first_name, last_name, customer_id,
        )
        print(f"Updated customer {customer_id}." if self.cursor.rowcount else "Customer not found.")

    def delete_customer(self):
        customer_id = self.read_customer_id()
        self.cursor.execute(
            "DELETE FROM restaurant.CUSTOMER WHERE customer_id = ?", customer_id
        )
        print(f"Deleted customer {customer_id}." if self.cursor.rowcount else "Customer not found.")

    def view_reservations_report(self):
        reservations = self.cursor.execute(
            """
            SELECT c.customer_id, c.first_name, c.last_name,
                   COUNT(*) AS reservation_count,
                   SUM(CAST(r.number_of_people AS BIGINT)) AS total_guests
            FROM restaurant.CUSTOMER AS c
            JOIN restaurant.RESERVATIONS AS r ON r.customer_id = c.customer_id
            GROUP BY c.customer_id, c.first_name, c.last_name
            ORDER BY c.customer_id
            """
        ).fetchall()
        if not reservations:
            print("No reservations found.")
        for customer_id, first_name, last_name, count, guests in reservations:
            print(f"{customer_id}: {first_name} {last_name} | {count} reservation(s) | {guests} guest(s)")

    @staticmethod
    def read_customer_id():
        try:
            customer_id = int(input("Customer ID: ").strip())
        except ValueError:
            customer_id = 0
        if not 1 <= customer_id <= 2_147_483_647:
            raise ValueError("Enter a valid positive customer ID.")
        return customer_id

    @staticmethod
    def read_names():
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()
        if not (1 <= len(first_name) <= 50 and 1 <= len(last_name) <= 50):
            raise ValueError("First and last names must each have 1 to 50 characters.")
        return first_name, last_name


def main():
    parser = argparse.ArgumentParser(description="Bob's Burger database console")
    parser.add_argument("--server", default="localhost", help="Local SQL Server instance")
    args = parser.parse_args()
    # Escape the instance name as a single ODBC connection string value.
    server = args.server.replace("}", "}}")
    try:
        connection = pyodbc.connect(
            "Driver={ODBC Driver 18 for SQL Server};"
            f"Server={{{server}}};Database=BobsBurgers;"
            "Trusted_Connection=Yes;TrustServerCertificate=Yes;",
            timeout=5,
            autocommit=True,
        )
    except pyodbc.Error as error:
        print(f"Could not connect to the BobsBurgers database: {error}", file=sys.stderr)
        return 1

    with closing(connection), closing(connection.cursor()) as cursor:
        RestaurantConsole(cursor).run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
