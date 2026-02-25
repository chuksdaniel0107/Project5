-- Creating the database
CREATE DATABASE customer_data;

-- Use the created database
USE customer_data;

-- Creating the table to store customer data
CREATE TABLE customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) DEFAULT 'Unknown',
    last_name VARCHAR(50) DEFAULT 'Unknown',
    age INT,
    sex VARCHAR(10),
    address_postcode VARCHAR(20),
    insurance_start_date VARCHAR(20),
    insurance_end_date VARCHAR(20),
    monthly_payment_amount DECIMAL(10, 2),
    payment_frequency VARCHAR(20),
    vehicle_make VARCHAR(50),
    vehicle_model VARCHAR(50),
    vehicle_year INT,
    salary DECIMAL(10, 2),
    pension DECIMAL(10, 2),
    source_type VARCHAR(10) -- To track the source (xml, json, csv, txt)
);