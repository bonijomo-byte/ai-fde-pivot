import sqlite3
import pandas as pd

#create in-memory SQLite database
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

#sample table and data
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
   ("Globex", "Need to add 5 more Power BI Pro seats before Friday"),
   ("Initech", "Exporting large CSVs times out with 504 error."),
  ],
)
conn.commit()

#query directly into pandas DataFrame
df = pd.read_sql_query("SELECT * FROM customer_tickets", conn)
print("---SQL Query Output in Python --")
print(df)

conn.close()
