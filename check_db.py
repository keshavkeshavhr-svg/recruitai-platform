import sqlite3

conn = sqlite3.connect('recruitai.db')
cursor = conn.cursor()

print("=== Screenings in Database ===")
cursor.execute("SELECT id, screening_name, status, total_candidates, created_at FROM screenings ORDER BY created_at DESC LIMIT 10")
for row in cursor.fetchall():
    print(f"ID: {row[0][:8]}..., Name: {row[1]}, Status: {row[2]}, Candidates: {row[3]}, Created: {row[4]}")

conn.close()
