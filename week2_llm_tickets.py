import os
import sqlite3
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load OPENAI_API_KEY from .env
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found. Check your .env file.")

client = OpenAI(api_key=api_key)

# 2. Create sample SQLite database and load tickets into pandas
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE customer_tickets (
    ticket_id INTEGER PRIMARY KEY,
    customer_name TEXT,
    issue_text TEXT
)
""")

cursor.executemany(
    "INSERT INTO customer_tickets (customer_name, issue_text) VALUES (?, ?)",
    [
        ("Acme Corp", "Dashboard fails to refresh after midnight ETL run."),
        ("Globex", "Need to add 5 more Power BI Pro seats before Friday."),
        ("Initech", "Exporting large CSVs times out with a 504 error."),
    ],
)
conn.commit()

df = pd.read_sql_query("SELECT * FROM customer_tickets", conn)
conn.close()

# 3. Classify each ticket's issue_text using OpenAI Responses API
allowed_categories = ["Technical Bug", "Licensing/Billing", "Performance"]
categories = []

for _, row in df.iterrows():
    response = client.responses.create(
        model="gpt-6-luna",
        instructions=(
            "You are a support triage classifier. Classify the customer issue into "
            "exactly one of these categories: Technical Bug, Licensing/Billing, "
            "or Performance. Return ONLY the category name with no punctuation."
        ),
        input=row["issue_text"],
    )
    label = (response.output_text or "").strip()
    categories.append(label if label in allowed_categories else f"Other ({label})")

df["category"] = categories

print("--- Categorized SQL Tickets ---")
print(df.to_string(index=False))
