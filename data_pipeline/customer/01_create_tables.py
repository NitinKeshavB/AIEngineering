import os
from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()

# Set your GCP project and dataset
PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("GCP_USER_DATASET_ID")

client = bigquery.Client(project=PROJECT_ID)

# Create dataset if it doesn't exist
dataset_ref = client.dataset(DATASET_ID)
try:
    client.get_dataset(dataset_ref)
except Exception:
    dataset = bigquery.Dataset(dataset_ref)
    dataset.location = "US"
    client.create_dataset(dataset)

# Define schemas
user_profile_schema = [
    bigquery.SchemaField("user_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("name", "STRING"),
    bigquery.SchemaField("email", "STRING"),
    bigquery.SchemaField("created_at", "TIMESTAMP"),
    bigquery.SchemaField("state", "STRING"),
    bigquery.SchemaField("country", "STRING"),
    bigquery.SchemaField("asset", "FLOAT"),
    bigquery.SchemaField("credit_score", "INTEGER"),
    bigquery.SchemaField("credit_balance", "FLOAT"),
    bigquery.SchemaField("checking_balance", "FLOAT"),
]

transaction_data_schema = [
    bigquery.SchemaField("transaction_id", "STRING", mode="REQUIRED"),
    bigquery.SchemaField("user_id", "STRING"),
    bigquery.SchemaField("amount", "FLOAT"),
    bigquery.SchemaField("currency", "STRING"),
    bigquery.SchemaField("transaction_date", "TIMESTAMP"),
    bigquery.SchemaField("description", "STRING"),
    bigquery.SchemaField("category", "STRING"),
]

# Create tables
tables = {
    "user_profile": user_profile_schema,
    "transaction_data": transaction_data_schema,
}

for table_name, schema in tables.items():
    table_ref = dataset_ref.table(table_name)
    table = bigquery.Table(table_ref, schema=schema)
    try:
        client.get_table(table_ref)
        print(f"Table {table_name} already exists.")
    except Exception:
        client.create_table(table)
        print(f"Created table {table_name}.")