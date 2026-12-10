# Group 7 - Class Activity 4: Transforming Data into Insights

**Institution:** Southern Alberta Institute of Technology (SAIT)  
**Program:** Bachelor of Technology – Software Development  
**Course:** DBAD 4000 – Advanced Database  
**Group:** 7  
**Company:** Prairie Pantry Grocers  
**Prepared by:** Duy Pham, Chris Findlay and Majd Alshahaf  
**Submission date:** December 9, 2026  
**GitHub repository:** [advdb-activity4-7](https://github.com/duyphamsait/advdb-activity4-7)

## Introduction

This activity combines sales, inventory and customer data in a retail data warehouse. PostgreSQL stores the data, Python supports the ETL process, and Plotly creates dashboards for sales and inventory analysis.

## 1. Data Warehouse Design

The warehouse uses the `retail_dw` database and `dw` schema. It has two fact tables and four dimension tables. The date, store and product dimensions are shared by both fact tables. Each sales record represents one sales line. Each inventory record represents one product at one store on a snapshot date.

| Table | Primary key | Purpose |
|---|---|---|
| dim_date | full_date | Date, month, year and week |
| dim_store | store_code | Store and region |
| dim_product | product_code | Product, category and supplier |
| dim_customer | customer_id | Customer and loyalty details |
| fact_sales | sale_line_id | Sales quantity, price and net sales |
| fact_inventory | snapshot_date, store_code, product_code | Stock levels and restocking |

The schema contains six primary keys and seven foreign keys. Sales links to all four dimensions; inventory links to date, store and product.

### Warehouse Schema

![Warehouse ERD](schema/Group7_Warehouse_ERD.png)

*Figure 1. Group 7 warehouse ERD.*

Source: [ERD image](schema/Group7_Warehouse_ERD.png) and [warehouse_schema.sql](schema/warehouse_schema.sql). The shared dimensions allow sales and inventory to be analyzed by date, store and product without repeating descriptive data in the fact tables.

## 2. Data Integration and ETL

The source data was generated using the course starter script `wk12_gl4_make_retail_data.py` for Group 7. The local ETL process reads five CSV files using Python and Pandas.

| Dataset | Source rows | Loaded rows |
|---|---:|---:|
| Stores | 4 | 4 |
| Products | 20 | 20 |
| Customers | 300 | 300 |
| Sales | 2,203 | 2,160 |
| Inventory | 960 | 960 |
| Date dimension | — | 84 |
| **Total** | **3,487** | **3,528** |

### ETL Steps

| Step | Method |
|---|---|
| Extract | Read the five CSV files. |
| Clean | Remove 43 duplicate sales rows; replace 18 missing loyalty values with `Unknown`. Standardize text and codes. |
| Transform | Convert dates, create the date dimension and calculate `net_sales = quantity × unit_price`. |
| Integrate | Check foreign keys against the dimension tables. |
| Load | Clear previous warehouse data and load dimensions before facts in one transaction. |
| Validate | Compare row counts and net sales with expected values. |

The local test loaded 3,528 rows. Net sales matched the expected $42,253.13 and no invalid net sales or foreign keys were found.

## Appendix A: Tools

- PostgreSQL 18 (tested with PostgreSQL 18.6)
- Python 3.12 and Conda
- Pandas
- SQLAlchemy and Psycopg
- Plotly and Kaleido
- Draw.io
- GitHub

### Assignment Structure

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
├── dashboards/
│   ├── sales_dashboard.html
│   └── inventory_dashboard.html
├── screenshots/
│   ├── sales_dashboard.png
│   └── inventory_dashboard.png
├── evidence/
│   └── analytics/
│       ├── run_1.txt
│       ├── run_2.txt
│       └── validation.txt
├── wk12_gl4_make_retail_data.py
├── requirements.txt
└── README.md
```

### Environment Setup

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

### PostgreSQL Setup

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

Create a local `.env` file in the project root with your PostgreSQL connection settings:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=retail_dw
DB_USER=your_username
DB_PASSWORD=your_password
```

If your local PostgreSQL configuration allows passwordless connections, leave `DB_PASSWORD` empty.

Do not commit `.env` to GitHub. Each team member should use their own local database configuration.

### Generate Source Data

The source data is generated using the instructor's `wk12_gl4_make_retail_data.py` script with `TEAM_NUMBER = 7`.

If the CSV files are already available in `gl4_data/`, this step can be skipped. Otherwise, run:

```bash
python wk12_gl4_make_retail_data.py
```

The Group 7 dataset contains:

| File | Rows |
|---|---:|
| stores.csv | 4 |
| products.csv | 20 |
| customers.csv | 300 |
| sales.csv | 2,203 |
| inventory.csv | 960 |
| **Total** | **3,487** |

The original CSV files are kept unchanged. Data cleaning is performed during the ETL process.

### Database Setup Details

#### Warehouse Schema Details

The warehouse uses two fact tables with shared dimensions. Natural keys are used to keep the design simple for this activity.

| Table | Type | Primary Key |
|---|---|---|
| dim_date | Dimension | full_date |
| dim_store | Dimension | store_code |
| dim_product | Dimension | product_code |
| dim_customer | Dimension | customer_id |
| fact_sales | Fact | sale_line_id |
| fact_inventory | Fact | snapshot_date, store_code, product_code |

The sales fact table stores one row per sales receipt line.

The inventory fact table stores one row per product, store and weekly snapshot.

The schema includes primary keys, foreign keys and check constraints to maintain data quality.

#### Entity Relationship Diagram

![Warehouse ERD](schema/Group7_Warehouse_ERD.png)

*Figure 1. Prairie Pantry Grocers data warehouse schema.*

- [Editable ERD](schema/Group7_Warehouse_ERD.drawio)
- [SQL Schema](schema/warehouse_schema.sql)

#### Run Database Setup

From the assignment root, run:

```bash
python scripts/01_setup.py
```

The script connects to PostgreSQL, creates the warehouse schema and verifies the tables and key constraints.

#### Setup Results

| Validation | Result |
|---|---|
| Database connection | Successful |
| Database | retail_dw |
| Schema | dw |
| Dimension tables | 4 |
| Fact tables | 2 |
| Total tables | 6 |
| Primary keys | 6 |
| Foreign keys | 7 |

The setup script can be run again without dropping existing tables. It does not load source data.

### ETL Implementation Details

The ETL process uses Python, Pandas and SQLAlchemy to extract, clean, transform and load data into PostgreSQL.

#### Extract

The script reads five CSV files from the `gl4_data/` folder.

The original source files are not modified.

#### Data Cleaning

The following cleaning steps are performed:

- Remove extra spaces from text values.
- Standardize city names.
- Standardize store and product codes.
- Replace missing loyalty tiers with `Unknown`.
- Remove duplicate sales records.
- Check missing values and duplicate primary keys.

| Data Issue | Records Fixed |
|---|---:|
| Missing loyalty tiers | 18 |
| Duplicate sales records | 43 |

#### Data Transformation

The cleaned data is prepared for the warehouse schema.

The transformation process includes:

- Convert date values to a consistent format.
- Create the date dimension.
- Generate year, month and week start values.
- Calculate net sales.
- Check relationships between fact and dimension tables.

Net sales are calculated using:

```text
net_sales = quantity * unit_price
```

The week start date is Monday.

#### Load Data

The dimension tables are loaded before the fact tables to maintain foreign key relationships.

The ETL script uses a full refresh method. Existing warehouse records are cleared before the cleaned data is loaded again.

The load process uses a database transaction. If an error occurs, the changes are rolled back.

Run the ETL script:

```bash
python scripts/02_etl.py
```

Only run this script against the intended local warehouse database.

#### ETL Results

| Warehouse Table | Rows |
|---|---:|
| dim_date | 84 |
| dim_store | 4 |
| dim_product | 20 |
| dim_customer | 300 |
| fact_sales | 2,160 |
| fact_inventory | 960 |
| **Total** | **3,528** |

The warehouse contains 3,528 records after cleaning and transformation.

The total net sales value is $42,253.13.

#### ETL Testing

The ETL process was tested for:

- Missing values
- Duplicate records
- Primary key values
- Foreign key relationships
- Warehouse row counts
- Net sales calculations

The script was run twice. Both runs produced identical console output.

ETL validation is summarized above. The available run logs and validation evidence are for the analytics stage:

- [Analytics Run 1](evidence/analytics/run_1.txt)
- [Analytics Run 2](evidence/analytics/run_2.txt)
- [Analytics Validation Results](evidence/analytics/validation.txt)

## 3. Analytics and Visualization

Python and Plotly are used to analyze sales and inventory data from the PostgreSQL data warehouse.

SQL queries join the fact and dimension tables to calculate business metrics and summarize data.

Two dashboards were created:

- Sales Performance Dashboard
- Inventory Performance Dashboard

Run the analytics script after completing the ETL process:

```bash
python scripts/03_analytics.py
```

The analytics script reads data from PostgreSQL without changing database records.

### Sales Performance Dashboard

The sales dashboard provides an overview of business performance from January 5 to March 29, 2026.

The dashboard includes:

- Total net sales
- Total transactions
- Net units sold
- Average transaction value
- Sales by store
- Weekly sales trend
- Top 5 products by net sales
- Sales by category

![Sales Performance Dashboard](screenshots/sales_dashboard.png)

*Figure 2. Sales Performance Dashboard from January 5 to March 29, 2026.*

[Download Interactive Sales Dashboard](dashboards/sales_dashboard.html)

#### Results and Team Analysis

The dashboard shows $42,253.13 in net sales, 867 transactions and 3,396 net units sold. Riverside has the highest net sales ($10,799.69), but sales performance is relatively similar across all four stores. Produce represents about 37% of total sales, making it the largest sales category. The company should maintain enough stock in this category to meet customer demand and reduce the risk of lost sales.

#### Sales Summary

| Metric | Result |
|---|---:|
| Total net sales | $42,253.13 |
| Sales records | 2,160 |
| Total transactions | 867 |
| Net units sold | 3,396 |
| Average transaction value | $48.73 |

Transactions are counted using the combination of store code, sale date and receipt number.

#### Sales by Store

| Store | Net Sales |
|---|---:|
| Riverside | $10,799.69 |
| Northgate | $10,672.06 |
| Downtown | $10,413.48 |
| Westhills | $10,367.90 |
| **Total** | **$42,253.13** |

#### Top 5 Products by Net Sales

| Product | Net Sales |
|---|---:|
| Spinach | $4,971.78 |
| Avocados | $4,234.62 |
| Laundry pods 30 | $3,344.80 |
| Yogurt 650 g | $2,979.06 |
| Apples 1 kg | $2,896.80 |

#### Sales by Category

| Category | Net Sales |
|---|---:|
| Produce | $15,614.27 |
| Pantry | $8,769.27 |
| Household | $7,737.80 |
| Dairy | $6,896.79 |
| Bakery | $3,235.00 |

### Inventory Performance Dashboard

The inventory dashboard provides information about stock levels and restocking needs.

The latest inventory snapshot is March 23, 2026.

The dashboard includes:

- Total units on hand
- Low stock items
- Out of stock items
- Healthy stock items
- Stock status by store
- Weekly restocking trend
- Inventory by category
- Top 5 restocking priorities

![Inventory Performance Dashboard](screenshots/inventory_dashboard.png)

*Figure 3. Inventory Performance Dashboard as of March 23, 2026.*

[Download Interactive Inventory Dashboard](dashboards/inventory_dashboard.html)

#### Results and Team Analysis

The latest snapshot shows 2,136 units on hand, 21 low-stock items, 59 healthy items and no out-of-stock items. About 26% of store-product items have low stock. Downtown has seven low-stock items, the highest among the four stores. Apples at Downtown have only one unit on hand, which is 19 units below the reorder point. The company should prioritize checking and restocking low-stock items at Downtown to reduce the risk of running out of products.

#### Inventory Summary

| Metric | Result |
|---|---:|
| Total units on hand | 2,136 |
| Store-product records | 80 |
| Low stock items | 21 |
| Out of stock items | 0 |
| Healthy stock items | 59 |
| Low stock rate | 26.25% |

#### Stock Status Rules

| Status | Condition |
|---|---|
| Out of stock | On hand equals zero |
| Low stock | On hand is above zero and at or below the reorder point |
| Healthy stock | On hand is above the reorder point |

#### Inventory by Store

| Store | Units on Hand | Low Stock | Healthy Stock |
|---|---:|---:|---:|
| Downtown | 451 | 7 | 13 |
| Northgate | 518 | 5 | 15 |
| Riverside | 607 | 5 | 15 |
| Westhills | 560 | 4 | 16 |
| **Total** | **2,136** | **21** | **59** |

#### Top 5 Restocking Priorities

| Store | Product | On Hand | Reorder Point | Gap |
|---|---|---:|---:|---:|
| Downtown | Apples 1 kg | 1 | 20 | 19 |
| Downtown | Yogurt 650 g | 2 | 20 | 18 |
| Riverside | Bananas | 2 | 20 | 18 |
| Westhills | Olive oil 1 L | 3 | 20 | 17 |
| Northgate | Butter 454 g | 1 | 17 | 16 |

The stock gap is calculated using:

```text
stock_gap = reorder_point - on_hand
```

### Business Findings

The following results were identified from the dashboards:

| Finding | Result |
|---|---|
| Highest sales by store | Riverside - $10,799.69 |
| Highest weekly sales | Week of March 9 - $3,912.34 |
| Top product by revenue | Spinach - $4,971.78 |
| Top sales category | Produce - $15,614.27 |
| Low stock rate | 26.25% |
| Store with most low stock items | Downtown - 7 items |
| Highest restocking priority | Apples 1 kg at Downtown |

Produce accounts for approximately 37% of total net sales.

Downtown has seven low stock items. Apples 1 kg at Downtown has only one unit remaining, compared with a reorder point of 20 units.

There are no out-of-stock items in the latest inventory snapshot. However, 21 out of 80 store-product records are at or below their reorder points.

These findings can help the business review sales performance and inventory needs. Produce accounts for approximately 37% of total net sales. Downtown has seven low-stock items; Apples 1 kg at Downtown has only one unit remaining against a reorder point of 20. The company should prioritize checking and restocking low-stock items at Downtown to reduce the risk of running out of products.

#### Analytics Testing

Nine validation checks were completed successfully.

| Validation | Result |
|---|---|
| Sales by store | Pass |
| Weekly sales | Pass |
| Sales by category | Pass |
| Inventory by store | Pass |
| Inventory by category | Pass |
| Inventory status total | Pass |
| Low stock by store | Pass |
| Out of stock by store | Pass |
| Restocking priority records | Pass |

The analytics script was run twice. Both runs produced identical console output.

Testing evidence:

- [Analytics Run 1](evidence/analytics/run_1.txt)
- [Analytics Run 2](evidence/analytics/run_2.txt)
- [Validation Results](evidence/analytics/validation.txt)

The HTML dashboards can be downloaded and opened in a web browser without an internet connection.

## 4. Cloud Deployment and Security

### Cloud Deployment

The data warehouse was developed and tested using a local PostgreSQL database.

For future cloud deployment, the warehouse could be hosted on a managed PostgreSQL service such as Neon.

The deployment process could include:

1. Create a cloud PostgreSQL database.
2. Configure the database connection.
3. Create the warehouse schema.
4. Adapt the local ETL configuration for the cloud database.
5. Load the cleaned data.
6. Run the analytics script.
7. Verify the results.

Cloud deployment is proposed for this activity. It has not been implemented or tested.

### User Access

Database users should have different permissions based on their responsibilities.

| User Role | Permission |
|---|---|
| Administrator | Manage the database and schema |
| ETL user | Read and load warehouse data |
| Analytics user | Read warehouse data only |

Each user should only have the permissions needed for their work.

### Data Encryption

Cloud database connections should use SSL/TLS encryption to protect data during transfer.

Encryption at rest should also be enabled or provided by the cloud database service.

Database credentials should be stored in environment variables or a local `.env` file.

Passwords and database connection strings should not be uploaded to GitHub.

### Backup and Recovery

Regular backups should be created to protect the warehouse from data loss.

PostgreSQL provides tools such as `pg_dump` and `pg_restore` for backup and recovery.

A managed cloud database may also provide automatic backups and point-in-time recovery, depending on the selected service and plan.

Backups should be tested regularly to make sure the database can be restored successfully.

## Appendix B: Run the Complete Project

After setting up the Python environment, PostgreSQL database and source data, run the following scripts in order:

```bash
conda activate advdb-activity7

python scripts/01_setup.py
python scripts/02_etl.py
python scripts/03_analytics.py
```

| Script | Purpose |
|---|---|
| 01_setup.py | Create and verify the warehouse schema |
| 02_etl.py | Clean, transform and load source data |
| 03_analytics.py | Analyze data and generate dashboards |

### View Dashboards

On macOS, run:

```bash
open dashboards/sales_dashboard.html
open dashboards/inventory_dashboard.html
```

On other operating systems, open the HTML files directly in a web browser.

### Generated Files

| Folder | Content |
|---|---|
| dashboards/ | Interactive HTML dashboards |
| screenshots/ | Dashboard images |
| evidence/analytics/ | Analytics testing and validation results |

## 5. Team Contributions

| Member | Assigned role | Contributions |
|---|---|
|---|---|---|
| Duy Pham | Warehouse design and setup | Created the schema and ERD, prepared datasets, set up the database, completed analytics and dashboards, and prepared the report. |
| Chris Findlay | ETL | Contributed to ETL and data integration. |
| Majd Alshahaf | Analytics and Visualization | Limited participation in the activity. |

## 6. AI Usage

ChatGPT was used to assist with brainstorming, exploring technical approaches and troubleshooting errors. It also helped improve the report’s structure, grammar and clarity.

## Conclusion

This assignment demonstrates how retail data can be cleaned, organized and analyzed using a PostgreSQL data warehouse.

The warehouse contains four dimension tables, two fact tables and 3,528 records.

The ETL process prepares the source data, while the analytics process creates two dashboards for sales and inventory analysis.

The local implementation and validation tests were completed successfully. The results provide useful information for reviewing sales performance and inventory needs.
