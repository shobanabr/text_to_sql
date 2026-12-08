# QueryPilot: Text to SQL

Ask a question in plain English, get a PostgreSQL query, review it, and run it. QueryPilot is a Streamlit app that uses an OpenAI model to turn questions into `SELECT` queries.

## Features

- Pick any available database and schema from dropdowns
- Browse tables, views, columns and data types in the sidebar
- Generate SQL from a natural language question
- Review the SQL before running it
- Preview tables with one click (no API call needed)
- View results as a table, with a bar chart for two-column results whose second column is numeric
- Export results as PNG, Excel or PDF

## How it works

1. The app reads table and column metadata from every listed schema in the selected database.
2. Your question and that metadata are sent to the OpenAI model. Table rows are not sent.
3. The generated SQL is shown on screen.
4. On **Run query**, it executes in a read-only transaction.

## Project structure

| File | Purpose |
|---|---|
| `streamlit_app.py` | User interface, results and exports |
| `main.py` | Converts a question to SQL |
| `mydb.py` | Database connection, metadata, query execution and export helpers |
| `shopping_orders.sql` | Sample PostgreSQL schema, data and test queries |
| `shopping_orders.db` | SQLite sample file (the app connects to PostgreSQL, not to this) |
| `requirement.txt` | Python dependencies |

## Getting started

### Prerequisites

- A recent version of Python 3
- A running PostgreSQL server with the `psql` client
- An OpenAI API key (for free-form questions)

### 1. Install

```bash
git clone https://github.com/shobanabr/text_to_sql.git
cd text_to_sql

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirement.txt
```

### 2. Load the sample database

```bash
createdb -U postgres shopping_orders
psql -U postgres -d shopping_orders -f shopping_orders.sql
```

The script also contains `CREATE DATABASE shopping_orders;`, so "already exists" errors for those lines are expected. The rest of the script continues.

### 3. Configure

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5432/postgres
OPENAI_API_KEY=your-api-key
OPENAI_MODEL=gpt-4o-mini
```

| Variable | Required | Default |
|---|---|---|
| `DATABASE_URL` | Recommended | `postgresql+psycopg://postgres:@localhost:5432/postgres` |
| `OPENAI_API_KEY` | For free-form questions | None |
| `OPENAI_MODEL` | No | `gpt-4o-mini` |

Do not commit `.env` to Git.

### 4. Run

```bash
streamlit run streamlit_app.py
```

Open http://localhost:8501.

## Usage

1. Select the `shopping_orders` database and a schema.
2. Type a question and press **Submit**.
3. Check the generated SQL, then press **Run query**.
4. Export the results if needed.

### Example questions

- When was the last order placed?
- Show daily orders and revenue.
- Who are the top 3 customers by total spend?
- Which products sold the most units?

## Sample data model

| Object | Description |
|---|---|
| `customer.customer_info` | Customer details |
| `customer.customer_order` | Order headers with date and status |
| `products.product` | Product catalogue |
| `orders.purchase_orders` | Order line items |
| `orders.vw_daily_orders` | View of daily orders, units and revenue |

## Security

The app accepts only queries that start with a read-only keyword and runs them in a read-only transaction. These checks are not a complete safeguard, so connect with a database user that has `SELECT` access only. Always review generated SQL before running it.

Example setup, run as an admin while connected to `shopping_orders`:

```sql
CREATE ROLE querypilot_ro LOGIN PASSWORD 'change-me';
GRANT CONNECT ON DATABASE shopping_orders TO querypilot_ro;
GRANT USAGE ON SCHEMA customer, products, orders TO querypilot_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA customer, products, orders TO querypilot_ro;
```

## Limitations

- The `postgres` database and the `public` schema are hidden from the dropdowns.
- The model receives column names and types, but not primary or foreign key relationships.
- PDF export uses a basic font, so characters such as `₹` can cause it to fail.
