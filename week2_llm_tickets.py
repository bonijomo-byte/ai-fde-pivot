
import os
import sqlite3
from typing import Literal
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

# 1. Load API key from .env
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found in .env")

client = OpenAI(api_key=api_key)


# 2. Define the structured JSON output schema
class TicketTriage(BaseModel):
    category: Literal["Technical Bug", "Licensing/Billing", "Performance"]
    priority: Literal["Low", "Medium", "High"]


# 3. Load sample tickets from SQLite into pandas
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

# 4. Classify each ticket into structured category and priority fields
categories = []
priorities = []

for _, row in df.iterrows():
    response = client.responses.parse(
        model="gpt-6-luna",
        instructions=(
            "You are a support triage assistant. Classify the ticket's "
            "category and priority level based on urgency and business impact."
        ),
        input=row["issue_text"],
        text_format=TicketTriage,
    )
    triage = response.output_parsed
    categories.append(triage.category)
    priorities.append(triage.priority)

df["category"] = categories
df["priority"] = priorities

print("--- Triaged SQL Tickets ---")
print(df.to_string(index=False))
