import os
import json
import base64
from dotenv import load_dotenv
from google.cloud import bigquery
from google.oauth2 import service_account

load_dotenv()

# Load base64-encoded service account JSON from env
base64_key = os.getenv("GCP_SERVICE_KEY_BASE64")
key_json = json.loads(base64.b64decode(base64_key).decode("utf-8"))
credentials = service_account.Credentials.from_service_account_info(key_json)
bigquery_client = bigquery.Client(credentials=credentials)

try:
    bigquery_client.query("SELECT 1").result()
    print("BigQuery client connection successful.")
except Exception as e:
    print(f"BigQuery client connection failed: {e}")