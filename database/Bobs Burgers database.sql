CREATE DATABASE BobsBurgers;
USE BobsBurgers;

--TABLES--

--EMPLOYEE--
CREATE TABLE BobsBurgers.EMPLOYEE (
    employee_id INT IDENTITY(1,1) PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(15),
    job_class VARCHAR(20) NOT NULL
        CHECK (job_class IN ('Owner', 'Manager', 'FOH', 'BOH'))
);
(

-- Create the Customer table
CREATE TABLE BobsBurgers.CUSTOMER (
    customer_id INT IDENTITY(1,1) PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL
);
GO
--Create the Reservation table
CREATE TABLE BobsBurgers.RESERVATIONS (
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
        REFERENCES BobsBurgers.CUSTOMER(customer_id)
);
GO

--Create the Menu table
CREATE TABLE BobsBurgers.MENU (
    menu_id INT IDENTITY(1,1) PRIMARY KEY,
    dishName VARCHAR(50) NOT NULL,
    description VARCHAR(255) NOT NULL,
    price DECIMAL(10,2) NOT NULL
        CHECK (price >= 0),
    allergenInfo VARCHAR(255)
);
GO

--Create the orders table
CREATE TABLE BobsBurgers.ORDERS (
    order_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_id INT NOT NULL,
    employee_id INT NOT NULL,

    FOREIGN KEY (customer_id)
        REFERENCES BobsBurgers.CUSTOMER(customer_id),

    FOREIGN KEY (employee_id)
        REFERENCES BobsBurgers.EMPLOYEE(employee_id)
);
GO
