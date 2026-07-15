import sqlite3

# Connect to database
conn = sqlite3.connect("blood.db")
cursor = conn.cursor()

# -----------------------------
# Donors Table
# -----------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS donors(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    blood_group TEXT,
    city TEXT,
    phone TEXT
)
""")

# -----------------------------
# Emergency Requests Table
# -----------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS emergency_requests(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_name TEXT,
    blood_group TEXT,
    hospital TEXT,
    city TEXT,
    contact TEXT
)
""")

# Save changes
conn.commit()

# Close connection
conn.close()

print("✅ Database Created Successfully!")
