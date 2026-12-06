USE master;
GO

-- #1 Create BobsBurgers if it does not already exist.
IF DB_ID(N'BobsBurgers') IS NULL
    CREATE DATABASE BobsBurgers;
GO

-- #2 Select the project database.
USE BobsBurgers;
GO

-- Keep setup out of other databases if USE failed in the previous batch.
IF DB_NAME() <> N'BobsBurgers'
    THROW 50001, 'Select the BobsBurgers database before running setup.', 1;

-- Preserve existing project tables and sample data on repeat runs.
IF SCHEMA_ID(N'restaurant') IS NOT NULL
BEGIN
    PRINT 'The restaurant schema already exists. Setup skipped; existing data was preserved.';
    RETURN;
END;

SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    -- #3 Create the restaurant schema in its own SQL batch.
    EXEC (N'CREATE SCHEMA restaurant AUTHORIZATION dbo;');

    -- #4 Create Table restaurant.EMPLOYEE
    CREATE TABLE restaurant.EMPLOYEE (
        employee_id INT IDENTITY(1,1) PRIMARY KEY,
        employee_name VARCHAR(100) NOT NULL,
        phone_number VARCHAR(15),
        job_class VARCHAR(20) NOT NULL
            CHECK (job_class IN ('Owner', 'Manager', 'FOH', 'BOH'))
    );

    -- #5 Create Table restaurant.CUSTOMER
    CREATE TABLE restaurant.CUSTOMER (
        customer_id INT IDENTITY(1,1) PRIMARY KEY,
        first_name VARCHAR(50) NOT NULL,
        last_name VARCHAR(50) NOT NULL
    );
    -- #6 Create Table restaurant.RESERVATIONS
    CREATE TABLE restaurant.RESERVATIONS (
        reservation_id INT IDENTITY(1,1) PRIMARY KEY,
        customer_id INT NOT NULL,
        reservation_time TIME NOT NULL,
        name VARCHAR(100) NOT NULL,
        phone VARCHAR(20),
        allergies VARCHAR(255),
        number_of_people INT NOT NULL
            CHECK (number_of_people > 0),
        reservation_date DATE NOT NULL,

        FOREIGN KEY (customer_id)
            REFERENCES restaurant.CUSTOMER(customer_id)
    );

    -- #7 Create Table restaurant.MENU
    CREATE TABLE restaurant.MENU (
        menu_id INT IDENTITY(1,1) PRIMARY KEY,
        dishName VARCHAR(50) NOT NULL,
        description VARCHAR(255) NOT NULL,
        price DECIMAL(10,2) NOT NULL
            CHECK (price >= 0),
        allergenInfo VARCHAR(255)
    );

    -- #8 Create Table restaurant.ORDERS
    CREATE TABLE restaurant.ORDERS (
        order_id INT IDENTITY(1,1) PRIMARY KEY,
        customer_id INT NOT NULL,
        employee_id INT NOT NULL,

        FOREIGN KEY (customer_id)
            REFERENCES restaurant.CUSTOMER(customer_id),

        FOREIGN KEY (employee_id)
            REFERENCES restaurant.EMPLOYEE(employee_id)
    );
    -- #9 Create Table restaurant.ORDER_ITEMS
    CREATE TABLE restaurant.ORDER_ITEMS (
        order_item_id INT IDENTITY(1,1) PRIMARY KEY,
        order_id INT NOT NULL,
        menu_id INT NOT NULL,
        quantity INT NOT NULL CHECK (quantity > 0),
        unit_price DECIMAL(10,2) NOT NULL CHECK (unit_price >= 0),

        FOREIGN KEY (order_id) REFERENCES restaurant.ORDERS(order_id),
        FOREIGN KEY (menu_id) REFERENCES restaurant.MENU(menu_id)
    );

    -- #10 Create Table restaurant.PAYMENT
    CREATE TABLE restaurant.PAYMENT (
        transaction_id INT IDENTITY(1,1) PRIMARY KEY,
        order_id INT NOT NULL,
        payment_method VARCHAR(30) NOT NULL,
        amount DECIMAL(10,2) NOT NULL CHECK (amount >= 0),
        tip DECIMAL(10,2) NOT NULL DEFAULT (0) CHECK (tip >= 0),
        number_of_checks INT NOT NULL DEFAULT (1)
            CHECK (number_of_checks > 0),

        FOREIGN KEY (order_id) REFERENCES restaurant.ORDERS(order_id)
    );

    -- #11 Create Table restaurant.TICKET_TIMES
    CREATE TABLE restaurant.TICKET_TIMES (
        ticket_id INT IDENTITY(1,1) PRIMARY KEY,
        order_id INT NOT NULL,
        customer_dining_minutes INT CHECK (customer_dining_minutes >= 0),
        recook_minutes INT CHECK (recook_minutes >= 0),
        food_prep_minutes INT CHECK (food_prep_minutes >= 0),

        FOREIGN KEY (order_id) REFERENCES restaurant.ORDERS(order_id)
    );

    -- #12 Create Table restaurant.INVENTORY
    CREATE TABLE restaurant.INVENTORY (
        inventory_item_id INT IDENTITY(1,1) PRIMARY KEY,
        ingredient_name VARCHAR(100) NOT NULL,
        quantity_on_hand DECIMAL(12,3) NOT NULL DEFAULT (0)
            CHECK (quantity_on_hand >= 0),
        unit VARCHAR(20) NOT NULL,
        reorder_level DECIMAL(12,3) NOT NULL CHECK (reorder_level >= 0)
    );
    -- #13 Add sample rows to restaurant.EMPLOYEE
    INSERT INTO restaurant.EMPLOYEE
        (employee_name, phone_number, job_class)
    VALUES
        ('Bob Belcher','404-510-2043','BOH'),
        ('Linda Belcher', '404-262-2975','Owner'),
        ('Tina Belcher', '770-367-2094', 'FOH'),
        ('Gene Belcher', '770-756-1186','FOH'),
        ('Louise Belcher', '770-118-2278', 'FOH');

    -- #14 Add sample rows to restaurant.CUSTOMER
    INSERT INTO restaurant.CUSTOMER
        (first_name, last_name)
    VALUES
        ('Teddy', 'Francisco'),
        ('Mort', 'Mortimer'),
        ('Jimmy', 'Pesto'),
        ('Regular', 'Customer'),
        ('Gayle', 'Genarro');

    -- #15 Add sample rows to restaurant.RESERVATIONS
    INSERT INTO restaurant.RESERVATIONS
        (customer_id, reservation_time, name,
         phone, allergies, number_of_people, reservation_date)
    VALUES
        (1, '18:00', 'Teddy Francisco',
         '404-555-0101', 'None', 2, '2026-11-20'),

        (2, '19:00', 'Mort Mortimer',
         '404-555-0102', 'Peanuts', 4, '2026-11-21'),

        (3, '18:30', 'Jimmy Pesto',
         '404-555-0103', 'None', 3, '2026-11-22'),

        (4, '20:00', 'Regular Customer',
         '770-555-0104', 'Shellfish', 2, '2026-11-23'),

        (5, '17:30', 'Gayle Genarro',
         '404-555-0105', 'Dairy', 3, '2026-11-24');

    -- #16 Add sample rows to restaurant.MENU
    INSERT INTO restaurant.MENU
        (dishName, description, price, allergenInfo)
    VALUES
        ('Cheeseburger', 'Beef patty with cheese, lettuce, and tomato', 8.99, 'Dairy, Gluten'),
        ('Burger of the Day', 'Special burger with rotating toppings', 10.99, 'Gluten'),
        ('French Fries', 'Crispy golden fries', 3.99, 'None'),
        ('Bacon Burger', 'Beef patty with bacon and cheese', 11.99, 'Dairy, Gluten'),
        ('Veggie Burger', 'Plant-based patty with fresh vegetables', 9.99, 'Gluten');

    -- #17 Add sample rows to restaurant.ORDERS
    INSERT INTO restaurant.ORDERS
        (customer_id, employee_id)
    VALUES
        (1, 3), -- Teddy served by Tina
        (2, 4), -- Mort served by Gene
        (3, 5), -- Jimmy served by Louise
        (4, 3), -- Regular Customer served by Tina
        (5, 2); -- Gayle served by Linda

    -- #18 Add sample rows to restaurant.ORDER_ITEMS
    INSERT INTO restaurant.ORDER_ITEMS
        (order_id, menu_id, quantity, unit_price)
    VALUES
        (1, 1, 2, 8.99),
        (2, 3, 1, 3.99),
        (3, 4, 1, 11.99);

    -- #19 Add sample rows to restaurant.PAYMENT
    INSERT INTO restaurant.PAYMENT
        (order_id, payment_method, amount, tip, number_of_checks)
    VALUES
        (1, 'Card', 17.98, 3.00, 1),
        (2, 'Cash', 3.99, 1.00, 1),
        (3, 'Card', 11.99, 2.00, 1);

    -- #20 Add sample rows to restaurant.TICKET_TIMES
    INSERT INTO restaurant.TICKET_TIMES
        (order_id, customer_dining_minutes, recook_minutes, food_prep_minutes)
    VALUES
        (1, 35, 0, 12),
        (2, 20, 0, 6),
        (3, 40, 5, 15);

    -- #21 Add sample rows to restaurant.INVENTORY
    INSERT INTO restaurant.INVENTORY
        (ingredient_name, quantity_on_hand, unit, reorder_level)
    VALUES
        ('Burger patties', 40, 'each', 10),
        ('Burger buns', 48, 'each', 12),
        ('Potatoes', 25.500, 'lb', 8.000);

    COMMIT TRANSACTION;
    PRINT 'BobsBurgers tables and sample data created successfully.';
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0
        ROLLBACK TRANSACTION;
    THROW;
END CATCH;
GO
