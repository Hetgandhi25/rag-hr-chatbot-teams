import sqlite3

# Connect to the database
conn = sqlite3.connect("chat_history.db")
cursor = conn.cursor()

try:
    # Select all messages
    cursor.execute("SELECT * FROM history")
    rows = cursor.fetchall()

    print(f"\nTotal Messages: {len(rows)}")
    print("-" * 50)
    print(f"{'ID':<5} {'Session':<15} {'Role':<10} {'Message'}")
    print("-" * 50)

    for row in rows:
        # row = (id, session_id, role, content, timestamp)
        print(f"{row[0]:<5} {row[1]:<15} {row[2]:<10} {row[3]}")

except Exception as e:
    print("Error reading database:", e)
finally:
    conn.close()