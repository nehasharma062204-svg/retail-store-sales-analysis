# =============================
# Retail Sales Analysis Project
# =============================

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import mysql.connector
from dotenv import load_dotenv

# -----------------------------
# 1️⃣ Load Environment Variables
# -----------------------------
load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

if not all([DB_HOST, DB_USER, DB_PASSWORD, DB_NAME]):
    raise ValueError("❌ Missing database environment variables")

# -----------------------------
# 2️⃣ Load CSV
# -----------------------------
df = pd.read_csv("Stores.csv")
print("CSV Loaded Successfully")
print("Columns:", df.columns.tolist())

# Clean column names
df.columns = df.columns.str.strip()

# -----------------------------
# 3️⃣ Data Cleaning
# -----------------------------
int_cols = [
    "Store_Area",
    "Items_Available",
    "Daily_Customer_Count",
    "Store_Sales"
]

for col in int_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

print("Data cleaned and converted to integers.")

# -----------------------------
# 4️⃣ Connect to MySQL
# -----------------------------
conn = mysql.connector.connect(
    host=DB_HOST,
    user=DB_USER,
    password=DB_PASSWORD,
    database=DB_NAME
)

cursor = conn.cursor()
print("MySQL Connected Successfully 🔐")

# -----------------------------
# 5️⃣ Insert Data (Bulk Insert)
# -----------------------------
insert_sql = """
INSERT INTO stores
(Store_Area, Items_Available, Daily_Customer_Count, Store_Sales)
VALUES (%s, %s, %s, %s)
"""

data = list(df[int_cols].itertuples(index=False, name=None))
cursor.executemany(insert_sql, data)
conn.commit()

print(f"{cursor.rowcount} records inserted successfully.")

# -----------------------------
# 6️⃣ Basic Analysis
# -----------------------------
print("\n--- Basic Statistics ---")
print(df.describe())

print("\n--- Correlation Matrix ---")
print(df[int_cols].corr())

# -----------------------------
# 7️⃣ Visualizations (FOR WINDOWS – SHOW ALL)
# -----------------------------
sns.set_theme(style="whitegrid")

# 1️⃣ Store Sales Distribution
plt.figure(figsize=(10, 6))
plt.hist(df["Store_Sales"], bins=20)
plt.title("Store Sales Distribution")
plt.xlabel("Store Sales")
plt.ylabel("Frequency")
plt.show(block=False)
plt.pause(1)

# 2️⃣ Store Area vs Store Sales
plt.figure(figsize=(10, 6))
plt.scatter(df["Store_Area"], df["Store_Sales"])
plt.title("Store Area vs Store Sales")
plt.xlabel("Store Area")
plt.ylabel("Store Sales")
plt.show(block=False)
plt.pause(1)

# 3️⃣ Average Store Sales vs Daily Customer Count
customer_sales = (
    df.groupby("Daily_Customer_Count")["Store_Sales"]
    .mean()
    .reset_index()
)

plt.figure(figsize=(12, 6))
plt.plot(
    customer_sales["Daily_Customer_Count"],
    customer_sales["Store_Sales"]
)
plt.title("Average Store Sales vs Daily Customer Count")
plt.xlabel("Daily Customer Count")
plt.ylabel("Average Store Sales")
plt.show(block=False)
plt.pause(1)

# 4️⃣ Correlation Heatmap
plt.figure(figsize=(8, 6))
sns.heatmap(df[int_cols].corr(), annot=True, cmap="coolwarm")
plt.title("Correlation Heatmap")
plt.show()  # last one can block

# -----------------------------
# 8️⃣ Close Connection
# -----------------------------
cursor.close()
conn.close()
print("MySQL connection closed ✅")