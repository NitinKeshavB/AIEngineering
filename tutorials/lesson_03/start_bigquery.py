import os
import json
import base64
from dotenv import load_dotenv
from google.cloud import bigquery
from google.oauth2 import service_account

load_dotenv()

# Load base64-encoded service account JSON from env
base64_key = os.getenv("GCP_SERVICE_KEY_BASE64")
if base64_key:
    key_json = json.loads(base64.b64decode(base64_key).decode("utf-8"))
    credentials = service_account.Credentials.from_service_account_info(key_json)
    bigquery_client = bigquery.Client(credentials=credentials)

# List all datasets in the current project and print their dataset IDs
print([d.dataset_id for d in bigquery_client.list_datasets()])

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET_ID = os.getenv("GCP_USER_DATASET_ID")

if PROJECT_ID and DATASET_ID:
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.user_profile"
    query = f"SELECT * FROM `{table_ref}` LIMIT 10"
    query_job = bigquery_client.query(query)
    results = query_job.result()

    for row in results:
        print(dict(row))
else:
    print("Missing PROJECT_ID or DATASET_ID environment variables.")