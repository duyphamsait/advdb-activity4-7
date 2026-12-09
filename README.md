# Class Activity 7 - Retail Data Warehouse

**Course:** DBAD 4000 - Advanced Database  
**Group:** 7  
**Company:** Prairie Pantry Grocers

## 1. Assignment Overview

This assignment integrates sales, inventory and customer data into a PostgreSQL data warehouse for business analysis. We use the simulated retail dataset provided by the instructor and a simple dimensional model with four dimension tables and two fact tables.

## 2. Tools

- PostgreSQL 18 (tested with PostgreSQL 18.6)
- Python 3.12 and Conda
- Pandas, SQLAlchemy and Psycopg
- Plotly and Kaleido
- Draw.io
- GitHub

## 3. Assignment Structure

```text
advdb-activity4-7/
├── gl4_data/
│   ├── stores.csv
│   ├── products.csv
│   ├── customers.csv
│   ├── sales.csv
│   └── inventory.csv
├── schema/
│   ├── Group7_Warehouse_ERD.drawio
│   ├── Group7_Warehouse_ERD.png
│   └── warehouse_schema.sql
├── scripts/
│   ├── 01_setup.py
│   ├── 02_etl.py
│   └── 03_analytics.py
├── screenshots/
├── wk12_gl4_make_retail_data.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 4. Environment Setup

Open a terminal in the assignment root. Make sure Conda and PostgreSQL are installed.

Create and activate the Python environment:

```bash
conda create -n advdb-activity7 python=3.12 -y
conda activate advdb-activity7
python -m pip install -r requirements.txt
```

Check the installed dependencies:

```bash
python -m pip check
```

## 5. PostgreSQL Setup

Start the PostgreSQL server and check its status:

```bash
psql --version
pg_isready
```

Create the database if it does not already exist:

```bash
psql -d postgres -c "CREATE DATABASE retail_dw;"
```

Check your PostgreSQL username:

```bash
psql -d postgres -c "SELECT current_user;"
```

Create a local configuration file:

```bash
cp .env.example .env
```

Update `.env` with your own PostgreSQL credentials:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=retail_dw
DB_USER=your_username
DB_PASSWORD=your_password
```

If your local PostgreSQL configuration allows passwordless connections, leave `DB_PASSWORD` empty. Do not commit `.env` to GitHub. Each team member should use their own local configuration.

## 6. Generate Source Data

The source data is generated using the instructor's `wk12_gl4_make_retail_data.py` script with `TEAM_NUMBER = 7`.

If the CSV files are already available in `gl4_data/`, this step can be skipped. Otherwise, run:

```bash
python wk12_gl4_make_retail_data.py
```

The generated Group 7 dataset contains:

| File | Rows |
|---|---:|
| stores.csv | 4 |
| products.csv | 20 |
| customers.csv | 300 |
| sales.csv | 2,203 |
| inventory.csv | 960 |
| **Total** | **3,487** |

Keep the original CSV files unchanged. Data cleaning will be performed during ETL.

## 7. Warehouse Schema

The warehouse uses two fact tables with shared dimensions. Natural keys are used to keep the design simple for this activity.

| Table | Type | Primary Key |
|---|---|---|
| dim_date | Dimension | full_date |
| dim_store | Dimension | store_code |
| dim_product | Dimension | product_code |
| dim_customer | Dimension | customer_id |
| fact_sales | Fact | sale_line_id |
| fact_inventory | Fact | snapshot_date, store_code, product_code |

The sales fact table stores one row per sales receipt line. The inventory fact table stores one row per product, store and weekly snapshot.

The schema includes primary keys, foreign keys and check constraints. The schema requires `net_sales` to equal `quantity * unit_price`.

![Warehouse ERD](schema/Group7_Warehouse_ERD.png)

- [Editable ERD](schema/Group7_Warehouse_ERD.drawio)
- [SQL schema](schema/warehouse_schema.sql)

## 8. Run Database Setup

From the assignment root, run:

```bash
python scripts/01_setup.py
```

The script connects to PostgreSQL, executes the warehouse SQL schema and verifies the table names and key constraint counts.

### Setup Results

The setup script was successfully tested on PostgreSQL 18.6 using the local `retail_dw` database.

```text
Connection successful.
Database: retail_dw
Warehouse schema created successfully.
Total tables: 6
Primary Keys: 6
Foreign Keys: 7
Database setup completed successfully.
```

The setup script can be run again without dropping existing tables. It does not load source data or validate individual foreign key relationships.

## 9. ETL and Data Integration

The ETL (Extract, Transform, Load) process integrates the original CSV files into the PostgreSQL retail data warehouse.

The ETL process is implemented in scripts/02_etl.py and consists of three main stages:

Extract

Read the five source CSV files: stores, products, customers, sales and inventory.

Load the source data using Python Pandas.

Check that the required source files are available before processing.

Transform

Clean and prepare the source data before loading it into the warehouse.

Handle missing values and inconsistent data.

Convert columns into appropriate data types.

Validate important fields and relationships between records.

Prepare the data to match the warehouse dimension and fact table structures.

Load

Load the transformed data into the PostgreSQL dw schema.

Populate the four dimension tables: dim_date, dim_store, dim_product and dim_customer.

Populate the two fact tables: fact_sales and fact_inventory.

Maintain primary key and foreign key relationships.

The ETL process uses Pandas and SQLAlchemy with the Psycopg PostgreSQL driver.

After loading, the warehouse data can be used for analytical queries, reporting and visualization.

## 10. Analytics and Visualization

The analytics component uses SQL queries and Python to analyze the retail data stored in the PostgreSQL data warehouse.

The analytical script is located at scripts/03_analytics.py. It connects to the warehouse, executes SQL queries, exports results to CSV files and generates visualizations using Plotly.

Analytical Queries

The following analyses are used to support business decision-making:

Monthly Sales Trends: Examines monthly revenue, quantities sold and transaction activity to identify sales patterns over time.

Sales by Store: Compares revenue and sales activity across the four store locations to identify high-performing locations.

Sales by Product Category: Analyzes revenue and units sold across product categories to identify which categories contribute most to overall sales.

Top 10 Products: Identifies the ten products generating the highest sales revenue to help management understand product performance.

Customer Loyalty Analysis: Compares sales revenue and purchasing activity across customer loyalty tiers to understand customer segments.

Inventory Analysis: Examines the latest inventory snapshot and identifies products with stock levels below their reorder points.

Visualizations and Dashboard

Plotly is used to generate visual representations of the analytical results.

The planned visualizations include:

Monthly sales revenue line chart.

Sales revenue by store bar chart.

Sales revenue by product category bar chart.

Top 10 products bar chart.

Inventory status chart.

Inventory shortage chart.

An interactive dashboard combines the main visualizations to provide an overview of the company's sales and inventory performance.

Output Files

The analytics script saves its results in the following locations:

screenshots/ – PNG charts for the project report and presentation.

reports/analytics/ – CSV exports of analytical query results and an interactive HTML dashboard.

Business Insights

The analytical results can help Prairie Pantry Grocers:

Identify monthly sales trends and changes in revenue.

Compare store performance and identify locations that may need improvement.

Understand which product categories and individual products generate the most revenue.

Evaluate purchasing activity across customer loyalty tiers.

Identify inventory shortages and products that may require restocking.

These insights can support better inventory planning, product selection and business decisions.

## 11. Team Responsibilities

Proposed division of work:

| Member | Responsibility |
|---|---|
| Duy | Dataset generation, warehouse design, SQL schema and database setup |
| Chris | ETL, data cleaning, transformation and validation |
| Majd | Analytical queries, dashboards, screenshots and business insights |
| All members | Documentation, cloud deployment and security discussion, final review and submission |

The final contribution table will reflect the actual work completed by each member.

## 12. Cloud Deployment and Security

The project uses PostgreSQL as its relational database management system and Python for database setup, ETL processing and analytics.

The current development environment uses a locally hosted PostgreSQL database named retail_dw.

The project can be deployed to a cloud-hosted PostgreSQL service in the future. A cloud deployment would allow team members to access the same warehouse remotely without maintaining separate local database copies.

Possible deployment options include:

Amazon Web Services (AWS) RDS for PostgreSQL.

Microsoft Azure Database for PostgreSQL.

Google Cloud SQL for PostgreSQL.

A cloud deployment would require updating the database connection settings and configuring secure network access.

Database Security

The following security practices are recommended:

Credential Protection: Database usernames and passwords are stored in a local .env file instead of being written directly into Python scripts.

GitHub Protection: The .env file is excluded from GitHub using .gitignore. Only .env.example is included in the repository.

Access Control: Database users should receive only the permissions required for their responsibilities.

Network Security: Cloud database connections should use encrypted connections and restrict access to authorized IP addresses or networks.

Data Protection: Regular database backups should be maintained to reduce the risk of data loss.

Secure Configuration: Database credentials should never be shared publicly or committed to the GitHub repository.

These practices help protect the warehouse, maintain data integrity and reduce unauthorized access.

## 13. AI Usage

ChatGPT was used to brainstorm the warehouse design, troubleshoot setup issues and draft this README.

AI assistance was used for brainstorming the dimensional warehouse design, troubleshooting PostgreSQL and Python setup issues, assisting with analytical SQL queries, developing the Python analytics script and improving the project README documentation.

All generated code and documentation should be reviewed and tested by the team before submission. The team remains responsible for verifying the accuracy of the SQL queries, Python scripts, database results and final project deliverables.
