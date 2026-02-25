# Importing Tools
# Importing required Python libraries for data processing, database interaction, and file handling
import csv              # For reading and processing CSV files
import json             # For parsing JSON data
import xml.etree.ElementTree as ET  # For parsing XML files
import random           # For selecting random samples of customers
import MySQLdb          # For direct MySQL database connections and schema updates
from pony.orm import Database, PrimaryKey, Optional, db_session, commit, select  # For ORM-based database operations
from datetime import datetime  # For handling date and time data if needed
import os               # For checking file existence and handling file paths

# Initializing PonyORM database
# Creating a Database object to manage ORM-based interactions with MySQL
db = Database()

# Defining Customer entity for MySQL
# Defining the Customer table structure using PonyORM's Entity class
# Each attribute corresponds to a column in the 'customers' table
class Customer(db.Entity):
    _table_ = 'customers'  # Specifies the table name in the database
    id = PrimaryKey(int, auto=True)  # Auto-incrementing primary key
    first_name = Optional(str, default='Unknown')  # Customer's first name, defaults to 'Unknown'
    last_name = Optional(str, default='Unknown')   # Customer's last name, defaults to 'Unknown'
    age = Optional(int, nullable=True)            # Customer's age, allows NULL
    sex = Optional(str, nullable=True)            # Customer's sex, allows NULL
    address_main = Optional(str, nullable=True)   # Main address line, allows NULL
    address_city = Optional(str, nullable=True)   # City of residence, allows NULL
    address_postcode = Optional(str, nullable=True)  # Postcode, allows NULL
    insurance_start_date = Optional(str, nullable=True)  # Insurance policy start date, allows NULL
    insurance_end_date = Optional(str, nullable=True)    # Insurance policy end date, allows NULL
    monthly_payment_amount = Optional(float, nullable=True)  # Monthly insurance payment, allows NULL
    payment_frequency = Optional(str, nullable=True)     # Payment frequency (e.g., monthly), allows NULL
    vehicle_make = Optional(str, nullable=True)          # Vehicle manufacturer, allows NULL
    vehicle_model = Optional(str, nullable=True)         # Vehicle model, allows NULL
    vehicle_year = Optional(int, nullable=True)          # Vehicle year, allows NULL
    salary = Optional(float, nullable=True)              # Customer's salary, allows NULL
    pension = Optional(float, nullable=True)             # Customer's pension amount, allows NULL
    retired = Optional(bool, nullable=True)              # Retirement status, allows NULL
    dependants = Optional(int, nullable=True)            # Number of dependants, allows NULL
    marital_status = Optional(str, nullable=True)        # Marital status, allows NULL
    company = Optional(str, nullable=True)               # Employer company, allows NULL
    commute_distance = Optional(float, nullable=True)    # Commute distance, allows NULL
    source_type = Optional(str, nullable=True)           # Source of the data (e.g., xml, json), allows NULL

# Data storage (in-memory)
# Initializing an empty list to store all customer data before merging
all_customers = []

# Defining expected columns for the customers table
# Specifying the schema for the 'customers' table to ensure consistency
# Each key-value pair represents a column name and its MySQL data type
expected_columns = {
    'id': 'INT AUTO_INCREMENT PRIMARY KEY',  # Primary key with auto-increment
    'first_name': 'VARCHAR(255) DEFAULT "Unknown"',  # First name with default value
    'last_name': 'VARCHAR(255) DEFAULT "Unknown"',   # Last name with default value
    'age': 'INT NULL',                              # Age, nullable
    'sex': 'VARCHAR(255) NULL',                     # Sex, nullable
    'address_main': 'VARCHAR(255) NULL',            # Main address, nullable
    'address_city': 'VARCHAR(255) NULL',            # City, nullable
    'address_postcode': 'VARCHAR(20) NULL',         # Postcode, nullable
    'insurance_start_date': 'VARCHAR(255) NULL',    # Insurance start date, nullable
    'insurance_end_date': 'VARCHAR(255) NULL',      # Insurance end date, nullable
    'monthly_payment_amount': 'FLOAT NULL',         # Monthly payment, nullable
    'payment_frequency': 'VARCHAR(255) NULL',       # Payment frequency, nullable
    'vehicle_make': 'VARCHAR(255) NULL',            # Vehicle make, nullable
    'vehicle_model': 'VARCHAR(255) NULL',           # Vehicle model, nullable
    'vehicle_year': 'INT NULL',                     # Vehicle year, nullable
    'salary': 'FLOAT NULL',                         # Salary, nullable
    'pension': 'FLOAT NULL',                        # Pension, nullable
    'retired': 'TINYINT(1) NULL',                   # Retired status, nullable
    'dependants': 'INT NULL',                       # Number of dependants, nullable
    'marital_status': 'VARCHAR(255) NULL',          # Marital status, nullable
    'company': 'VARCHAR(255) NULL',                 # Company, nullable
    'commute_distance': 'FLOAT NULL',               # Commute distance, nullable
    'source_type': 'VARCHAR(255) NULL'              # Data source type, nullable
}

# Updating table schema in MySQL
# Ensuring the 'customers' table schema matches the expected structure
def update_table_schema():
    try:
        # Connecting to MySQL database with specified credentials
        db_conn = MySQLdb.connect(
            host='europa.ashley.work',  # Remote host
            user='student_bh12xy',      # User with student ID
            passwd='iE93F2@8EhM@1zhD&u9M@K',  # Provided password
            db='student_bh12xy'         # Database with student ID
        )
        cursor = db_conn.cursor()

        # Checking if the 'customers' table exists in the database
        cursor.execute("SHOW TABLES LIKE 'customers';")
        table_exists = cursor.fetchone()

        if not table_exists:
            print("Table 'customers' does not exist. It will be created by PonyORM.")
            return

        # Retrieving current columns in the 'customers' table
        cursor.execute("DESCRIBE customers;")
        current_columns = {row[0]: row[1] for row in cursor.fetchall()}

        # Identifying columns missing from the current table schema
        missing_columns = {col: dtype for col, dtype in expected_columns.items() if col not in current_columns}

        if not missing_columns:
            print("All columns are present in the customers table.")
        else:
            # Adding missing columns to the table
            for col, dtype in missing_columns.items():
                try:
                    cursor.execute(f"ALTER TABLE customers ADD {col} {dtype};")
                    print(f"Added column: {col} with type {dtype}")
                except MySQLdb.Error as e:
                    print(f"Error adding column {col}: {e}")

            # Committing schema changes to the database
            db_conn.commit()
            print("Table schema updated successfully!")

        # Closing cursor and database connection
        cursor.close()
        db_conn.close()

    except MySQLdb.Error as e:
        print(f"Error updating table schema: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

# Extracting data from XML file
def extract_xml(file_path):
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        customers = []
        for user in root.findall('user'):
            cust = {
                'first_name': user.get('firstName', 'Unknown'),
                'last_name': user.get('lastName', 'Unknown'),
                'age': int(user.get('age')) if user.get('age') and user.get('age').isdigit() else None,
                'sex': user.get('sex'),
                'retired': user.get('retired') == 'True' if user.get('retired') else None,
                'dependants': int(user.get('dependants')) if user.get('dependants') and user.get('dependants').isdigit() else None,
                'marital_status': user.get('marital_status'),
                'salary': float(user.get('salary')) if user.get('salary') and user.get('salary').replace('.', '').isdigit() else None,
                'pension': float(user.get('pension')) if user.get('pension') and user.get('pension').replace('.', '').isdigit() else None,
                'company': user.get('company'),
                'commute_distance': float(user.get('commute_distance')) if user.get('commute_distance') and user.get('commute_distance').replace('.', '').isdigit() else None,
                'address_postcode': user.get('address_postcode'),
                'source_type': 'xml'
            }
            customers.append(cust)
        return customers
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
        return []
    except ET.ParseError:
        print(f"Error: {file_path} is not a valid XML file or contains unexpected data.")
        return []
    except Exception as e:
        print(f"Error processing {file_path}: {str(e)}")
        return []

# Extracting data from JSON file
def extract_json(file_path):
    try:
        with open(file_path, 'r') as file:
            data = json.load(file)
        customers = []
        if isinstance(data, dict):
            data = [data]
        for item in data:
            customers.append({
                'first_name': item.get('firstName', 'Unknown'),
                'last_name': item.get('lastName', 'Unknown'),
                'age': int(item.get('age', 0)) if item.get('age') and str(item.get('age')).isdigit() else None,
                'address_main': item.get('address_main'),
                'address_city': item.get('address_city'),
                'address_postcode': item.get('address_postcode'),
                'insurance_start_date': item.get('insurance_start_date'),
                'insurance_end_date': item.get('insurance_end_date'),
                'monthly_payment_amount': float(item.get('monthly_payment_amount', '£0').replace('£', '')) if item.get('monthly_payment_amount') else None,
                'payment_frequency': item.get('payment_frequency'),
                'source_type': 'json'
            })
        return customers
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
        return []
    except json.JSONDecodeError:
        print(f"Error: {file_path} is not a valid JSON file or contains unexpected data.")
        return []
    except Exception as e:
        print(f"Error processing {file_path}: {str(e)}")
        return []

# Extracting data from CSV file
def extract_csv(file_path):
    try:
        customers = []
        with open(file_path, 'r') as file:
            reader = csv.DictReader(file, fieldnames=['firstName', 'lastName', 'age', 'sex', 'vehicle_make', 'vehicle_model', 'vehicle_year'])
            next(reader)  # Skipping header row
            for row in reader:
                if row['firstName']:
                    customers.append({
                        'first_name': row['firstName'],
                        'last_name': row['lastName'],
                        'age': int(row['age']) if row['age'].isdigit() else None,
                        'sex': row['sex'],
                        'vehicle_make': row['vehicle_make'],
                        'vehicle_model': row['vehicle_model'],
                        'vehicle_year': int(row['vehicle_year']) if row['vehicle_year'].isdigit() else None,
                        'source_type': 'csv'
                    })
        return customers
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
        return []
    except csv.Error:
        print(f"Elimination: {file_path} is not a valid CSV file or contains unexpected data.")
        return []
    except Exception as e:
        print(f"Error processing {file_path}: {str(e)}")
        return []

# Extracting data from TXT file
def extract_txt(file_path):
    try:
        customers = []
        with open(file_path, 'r') as file:
            for line in file:
                parts = line.split()
                if 'Congratulations' in line:
                    first_name = next((p.replace('!', '') for p in parts if '!' in p), 'Unknown')
                    customers.append({
                        'first_name': first_name,
                        'last_name': 'Unknown',
                        'age': None,
                        'salary': 2100,
                        'source_type': 'txt'
                    })
                elif 'Happy Birthday' in line:
                    age_index = -1
                    for i, part in enumerate(parts):
                        if part == "You're":
                            age_index = i + 1
                            break
                    age = int(parts[age_index]) if age_index != -1 and age_index < len(parts) and parts[age_index].isdigit() else None
                    first_name = next((p.replace('Ms', '').replace('!', '') for p in parts if 'Ms' in p), 'Unknown')
                    last_name = next((p.replace('!', '') for p in parts if '!' in p and p != first_name), 'Unknown')
                    customers.append({
                        'first_name': first_name,
                        'last_name': last_name,
                        'age': age,
                        'source_type': 'txt'
                    })
                elif 'pension policy' in line:
                    for part in reversed(parts):
                        cleaned_part = part.replace('£', '').replace('.', '')
                        if cleaned_part.isdigit():
                            pension = float(cleaned_part) * 1.0015
                            customers.append({
                                'first_name': 'Ms Cox',
                                'last_name': 'Unknown',
                                'pension': pension,
                                'source_type': 'txt'
                            })
                            break
                    else:
                        print(f"Warning: No valid pension amount found in line: {line.strip()}")
        return customers
    except FileNotFoundError:
        print(f"Error: File {file_path} not found.")
        return []
    except Exception as e:
        print(f"Error processing {file_path}: {str(e)}")
        return []

# Transforming data based on source type
def transform_data(raw_data, source_type):
    if source_type == 'xml':
        return extract_xml(raw_data)
    elif source_type == 'json':
        return extract_json(raw_data)
    elif source_type == 'csv':
        return extract_csv(raw_data)
    elif source_type == 'txt':
        return extract_txt(raw_data)
    return []

# Merging customer data from all sources
def merge_data():
    global all_customers
    merged_customers = {}
    for customer in all_customers:
        key = (customer['first_name'].lower(), customer['last_name'].lower())
        if key not in merged_customers:
            merged_customers[key] = {
                'first_name': customer['first_name'],
                'last_name': customer['last_name'],
                'age': None,
                'sex': None,
                'address_main': None,
                'address_city': None,
                'address_postcode': None,
                'insurance_start_date': None,
                'insurance_end_date': None,
                'monthly_payment_amount': None,
                'payment_frequency': None,
                'vehicle_make': None,
                'vehicle_model': None,
                'vehicle_year': None,
                'salary': None,
                'pension': None,
                'retired': None,
                'dependants': None,
                'marital_status': None,
                'company': None,
                'commute_distance': None,
                'source_type': set([customer['source_type']])
            }
        else:
            for field, value in customer.items():
                if value is not None and merged_customers[key][field] is None and field != 'source_type':
                    merged_customers[key][field] = value
                elif value is not None and field == 'source_type':
                    merged_customers[key][field].add(value)
    for key in merged_customers:
        source_type_str = ', '.join(merged_customers[key]['source_type'])
        if len(source_type_str) > 255:
            print(f"Warning: Truncating source_type for {merged_customers[key]['first_name']} {merged_customers[key]['last_name']} from {len(source_type_str)} to 255 characters")
            source_type_str = source_type_str[:255]
        merged_customers[key]['source_type'] = source_type_str
    all_customers = list(merged_customers.values())

# Loading data into MySQL database
@db_session
def load_data(sampled_customers):
    for customer in sampled_customers:
        try:
            Customer(
                first_name=customer['first_name'],
                last_name=customer['last_name'],
                age=customer['age'],
                sex=customer['sex'],
                address_main=customer['address_main'],
                address_city=customer['address_city'],
                address_postcode=customer['address_postcode'],
                insurance_start_date=customer['insurance_start_date'],
                insurance_end_date=customer['insurance_end_date'],
                monthly_payment_amount=customer['monthly_payment_amount'],
                payment_frequency=customer['payment_frequency'],
                vehicle_make=customer['vehicle_make'],
                vehicle_model=customer['vehicle_model'],
                vehicle_year=customer['vehicle_year'],
                salary=customer['salary'],
                pension=customer['pension'],
                retired=customer['retired'],
                dependants=customer['dependants'],
                marital_status=customer['marital_status'],
                company=customer['company'],
                commute_distance=customer['commute_distance'],
                source_type=customer['source_type']
            )
        except Exception as e:
            print(f"Error loading customer {customer['first_name']} {customer['last_name']}: {str(e)}")
    commit()

# Querying and displaying data from database
@db_session
def query_data():
    customers = Customer.select()[:]
    print(f"\nData from MySQL Database ({len(customers)} records):")
    for customer in customers:
        print(f"Customer: {customer.first_name} {customer.last_name}, Age: {customer.age}, Postcode: {customer.address_postcode}")
        if customer.vehicle_make:
            print(f"  Vehicle: {customer.vehicle_make} {customer.vehicle_model} ({customer.vehicle_year})")
        if customer.insurance_start_date:
            print(f"  Policy: Start {customer.insurance_start_date}, Payment: £{customer.monthly_payment_amount}")
        if customer.salary:
            print(f"  Salary: £{customer.salary}")
        if customer.pension:
            print(f"  Pension: £{customer.pension}")
        if customer.company:
            print(f"  Company: {customer.company}")
        if customer.source_type:
            print(f"  Source Type: {customer.source_type}")

if __name__ == "__main__":
    update_table_schema()

    # Binding PonyORM to MySQL database with specified credentials
    db.bind(provider='mysql', host='europa.ashley.work', user='student_bh12xy', passwd='iE93F2@8EhM@1zhD&u9M@K', db='student_bh12xy')
    db.generate_mapping(create_tables=True)

    # Defining file paths for input data
    base_path = "C:\\Users\\Hp\\Documents\\pythonnew\\code\\"
    xml_file = base_path + "customer_data.xml"
    json_file = base_path + "insurance_policy_data.json"
    csv_file = base_path + "vehicle_data.csv"
    txt_file = base_path + "flagged_data.txt"

    # Verifying that all input files exist
    for file_path in [xml_file, json_file, csv_file, txt_file]:
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")

    # Processing each file and extracting customer data
    for file_path, source in [(xml_file, 'xml'), (json_file, 'json'), (csv_file, 'csv'), (txt_file, 'txt')]:
        transformed = transform_data(file_path, source)
        all_customers.extend(transformed)

    # Merging customer data to remove duplicates
    merge_data()

    # Randomly selecting 2 to 5 customers for database insertion
    sample_size = random.randint(2, 5)
    if len(all_customers) < sample_size:
        sampled_customers = all_customers
        print(f"Warning: Only {len(all_customers)} customers available, using all.")
    else:
        sampled_customers = random.sample(all_customers, sample_size)
        print(f"Selected {sample_size} random customers for insertion.")

    # Printing sampled customers for debugging purposes
    print("\nSampled Customers to Insert:")
    for customer in sampled_customers:
        print(f"Customer: {customer['first_name']} {customer['last_name']}, Source Type: {customer['source_type']}, Length: {len(customer['source_type']) if customer['source_type'] else 0}")

    # Loading sampled customer data into the MySQL database
    load_data(sampled_customers)

    # Querying and displaying all customer data from the database
    query_data()