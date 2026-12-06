# Bob's Burger

CSE 3153 Database Systems project by Meghan, Ethan, Enock, and Abiniam. The Python console reads and updates restaurant records stored in Microsoft SQL Server through pyodbc.

## Set up the database

1. Install [SQL Server Developer or Express](https://www.microsoft.com/en-us/sql-server/sql-server-downloads), [SQL Server Management Studio 22](https://learn.microsoft.com/sql/ssms/install/install), [Microsoft ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server), and [Python 3](https://www.python.org/downloads/).
2. Start SQL Server and connect in SSMS 22 using Windows Authentication. Use `localhost` for a default instance or the installed instance name, such as `.\SQLEXPRESS`. Your Windows account needs permission to create the database for initial setup and to read and write its project tables for the demo.
3. Open [database/FinalProject.sql](database/FinalProject.sql) in SSMS and execute the entire file. Refresh **Databases** and expand **BobsBurgers → Tables**. The script creates and seeds the nine tables under the `restaurant` schema. `GO` separates batches in SSMS and sqlcmd. It is a client directive, so pyodbc executes individual SQL statements without it.
4. Running setup again skips an existing `restaurant` schema. For a fresh demo, use a separate SQL Server instance where `BobsBurgers` is absent and run the same file.

## Run the console

From the repository root:

```powershell
python -m pip install -r app/requirements.txt
python app/main.py
```

For a named instance, use the same server name that worked in SSMS:

```powershell
python app/main.py --server '.\SQLEXPRESS'
```

The default target is `localhost`, and the database is `BobsBurgers`. ODBC Driver 18 uses `Trusted_Connection=Yes` for Windows Authentication. The console exits with an error if it cannot open the database. The connection trusts the local development server certificate.

## Database tables

| Table | Purpose and relationships |
| --- | --- |
| EMPLOYEE | Employee names, phone numbers, and roles. |
| CUSTOMER | Customer names. |
| RESERVATIONS | Bookings, guest counts, and reservation details. Each booking references a customer. |
| MENU | Dishes, descriptions, current prices, and allergen information. |
| ORDERS | Order headers. Each references a customer and the employee responsible for the order. |
| ORDER_ITEMS | Quantities and historical unit prices. Each line references an order and a menu item. |
| PAYMENT | Payment method, amount, tip, and check count for an order. |
| TICKET_TIMES | Prep, dining, and recook times for an order. |
| INVENTORY | Ingredient quantities, units, and reorder levels. |

All nine tables have primary keys. The seven foreign keys link dependent records to their parent rows. The seed data includes five employees, customers, reservations, dishes, and orders each, plus three order lines, payments, ticket records, and inventory records each.

## Console operations

| Option | Action |
| --- | --- |
| 1–3 | View Menu, Customers, or Employees. |
| 4 | Add Customer with a first and last name. |
| 5 | Add Menu Item with a name, description, price, and optional allergen information. |
| 6 | Update Menu Price by item ID. |
| 7 | Delete Menu Item by ID. SQL Server protects dishes referenced by order lines. |
| 8 | Show the Order Summary Report. |
| 9 | Exit. |

The report joins orders to customers and employees, then left joins order items. `GROUP BY` produces one row per order. Item counts sum quantities, and totals sum quantity times the historical unit price. Payments and tips are outside the report total. Sample orders 4 and 5 illustrate how orders without lines appear with zero items and $0.00. Order entry, payments, and inventory administration are outside the console menu.

## Narrated demonstration (3–5 minutes)

- **0:00–0:45** Open SSMS 22, show the SQL Server connection and the nine `restaurant` tables, and run the setup script or confirm the database is already seeded.
- **0:45–1:15** Start the console and use option 1 to demonstrate SELECT.
- **1:15–2:45** Use option 5 to insert a temporary dish named `Demo Burger` priced at `4.25`. Note its new ID. Use option 6 to change that price to `5.50`, then option 7 to delete the same temporary dish. In SSMS, rerun the query below after each write to show the inserted row, updated price, and empty result after deletion.
- **2:45–3:45** Use option 8 to show the JOIN report. Point out Teddy's two items totaling $17.98 and the zero totals for orders 4 and 5. Exit with option 9.

```sql
SELECT menu_id, dishName, price
FROM BobsBurgers.restaurant.MENU
WHERE dishName = 'Demo Burger'
ORDER BY menu_id;
```

Add the narrated YouTube video link to the submission before turning in the SQL script and console folder.
