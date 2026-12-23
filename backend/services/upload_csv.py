# upload_csv.py
# -----------------------------------------------
# ETL loader for the FinSight dataset.
# Reads the generated CSVs from backend/data/ (see generate_finsight_data.py)
# and bulk-loads them into the MySQL `FinSight` database.
#
# Run:  python backend/services/upload_csv.py
# -----------------------------------------------
import os
import mysql.connector

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # backend/
DATA_DIR = os.path.join(BASE_DIR, "data")

# DB config comes from the same environment variables as backend/db.py
DB_CONFIG = dict(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_LOAD_USER", os.getenv("DB_USER", "root")),
    password=os.getenv("DB_LOAD_PASSWORD", os.getenv("DB_PASSWORD", "1234")),
    database=os.getenv("DB_NAME", "FinSight"),
)

conn = mysql.connector.connect(**DB_CONFIG, autocommit=False)
cursor = conn.cursor()

# Date columns to handle
date_cols = [
    'fromdate', 'duedate', 'created_date', 'lastmodified_date', 'emi_cleared_on',
    'submittedon_date', 'approvedon_date', 'activation_date', 'closedon_date',
    'calculated_maturedon_date', 'opening_date', 'overdue_since_date_derived',
    'date_of_birth', 'office_joining_date', 'reactivated_on_date'
]


def ensure_schema():
    # Create every table from backend/schema.sql (safe to re-run).
    with open(os.path.join(BASE_DIR, "schema.sql")) as f:
        statements = [st.strip() for st in f.read().split(";") if st.strip()]
    for st in statements:
        body = "\n".join(l for l in st.splitlines() if not l.strip().startswith("--")).strip()
        if body:
            cursor.execute(body)
    conn.commit()


def _legacy_group_schema():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS group_ (
            id INT PRIMARY KEY,
            status_enum INT,
            activation_date DATE,
            office_id INT,
            staff_id INT,
            display_name VARCHAR(200),
            hierarchy VARCHAR(100),
            closedon_date DATE,
            account_no VARCHAR(50),
            version INT
        )
    """)


def reset_tables():
    cursor.execute("SET FOREIGN_KEY_CHECKS=0")
    for t in ["arrears", "loan_repayment", "loan", "group_", "client", "office", "org"]:
        cursor.execute(f"TRUNCATE TABLE {t}")
    cursor.execute("SET FOREIGN_KEY_CHECKS=1")
    conn.commit()


def load_file(file_name, table_name, columns, is_excel=False):
    import pandas as pd

    file_path = os.path.join(DATA_DIR, file_name)
    df = pd.read_excel(file_path) if is_excel else pd.read_csv(file_path)

    df.columns = df.columns.str.strip()
    df = df.where(pd.notnull(df), None)
    df = df.replace({pd.NA: None, 'nan': None, 'NaN': None, 'NAN': None, '': None})

    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce', dayfirst=False).dt.strftime('%Y-%m-%d')
            df[col] = df[col].where(pd.notnull(df[col]), None)

    sql = f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({','.join(['%s'] * len(columns))})"
    rows = df[columns].values.tolist()

    BATCH = 5000
    for i in range(0, len(rows), BATCH):
        cursor.executemany(sql, rows[i:i + BATCH])
    conn.commit()
    print(f"  loaded {len(df):,} rows into `{table_name}` from {file_name}")


# ---------------------------------------------------------------------------
load_tasks = [
    {
        "file": "new_ORG.csv",
        "table": "org",
        "columns": ["zone", "branch", "branch_name", "zonal_head", "cm_id",
                    "circle_manager", "actual_state", "zh_id"],
    },
    {
        "file": "new_office.csv",
        "table": "office",
        "columns": ["id", "hierarchy", "name", "opening_date", "bm_staff_id",
                    "activation_date", "activatedby_userid", "version"],
    },
    {
        "file": "new_group.csv",
        "table": "group_",
        "columns": ["id", "status_enum", "activation_date", "office_id", "staff_id",
                    "display_name", "hierarchy", "closedon_date", "account_no", "version"],
    },
    {
        "file": "new_client.csv",
        "table": "client",
        "columns": ["id", "account_no", "office_joining_date", "office_id", "staff_id",
                    "display_name", "date_of_birth", "submittedon_date", "activatedon_userid",
                    "closedon_userid", "client_classification_cv_id", "reactivated_on_date",
                    "reactivated_on_userid"],
    },
    {
        "file": "new_loan.csv",
        "table": "loan",
        "columns": ["id", "account_no", "client_id", "group_id", "product_id", "loan_officer_id",
                    "principal_amount_proposed", "approved_principal", "annual_nominal_interest_rate",
                    "number_of_repayments", "submittedon_date", "approvedon_date",
                    "principal_disbursed_derived", "principal_outstanding_derived",
                    "interest_charged_derived", "interest_outstanding_derived",
                    "fee_charges_charged_derived", "total_expected_repayment_derived",
                    "total_outstanding_derived", "fixed_emi_amount", "broken_period_interest",
                    "calculated_maturedon_date"],
    },
    {
        "file": "new_loan_repayment.csv",
        "table": "loan_repayment",
        "columns": ["id", "loan_id", "fromdate", "duedate", "installment", "principal_amount",
                    "principal_completed_derived", "interest_amount", "interest_completed_derived",
                    "completed_derived", "createdby_id", "created_date", "lastmodifiedby_id",
                    "lastmodified_date", "emi_cleared_on"],
    },
    {
        "file": "cleaned_arrears.csv",
        "table": "arrears",
        "columns": ["loan_id", "principal_overdue_derived", "interest_overdue_derived",
                    "fee_charges_overdue_derived", "penalty_charges_overdue_derived",
                    "total_overdue_derived", "overdue_since_date_derived", "dpd_days"],
    },
]

if __name__ == "__main__":
    print("Ensuring schema...")
    ensure_schema()
    print("Resetting tables...")
    reset_tables()
    for task in load_tasks:
        print(f"Loading {task['table']}...")
        load_file(task["file"], task["table"], task["columns"])
    cursor.close()
    conn.close()
    print("Done. FinSight database is populated.")
