import os
from dotenv import load_dotenv
from google.cloud import bigquery

load_dotenv()

# Set your GCP project and dataset
PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("GCP_USER_DATASET_ID")
DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")

client = bigquery.Client(project=PROJECT_ID)

# Table file mapping
tables = {
    "user_profile": "user_profile.csv",
    "transaction_data": "transaction_data.csv",
}

for table_name, csv_file in tables.items():
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"
    file_path = os.path.join(DATA_DIR, csv_file)
    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,
        skip_leading_rows=1,
        autodetect=True,
        write_disposition="WRITE_TRUNCATE",
    )
    with open(file_path, "rb") as f:
        load_job = client.load_table_from_file(f, table_id, job_config=job_config)
    load_job.result()  # Waits for the job to complete
    print(f"Loaded {csv_file} into {table_id}")

print("Ingestion complete.")