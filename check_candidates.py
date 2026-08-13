import sqlite3

conn = sqlite3.connect('recruitai.db')
c = conn.cursor()

screening_id = "28c2e965-2dd8-4ee5-88c9-470adbcc9fde"

print("=== Candidates ===")
c.execute("SELECT id, screening_id, name, filename FROM candidates WHERE screening_id = ?", (screening_id,))
candidates = c.fetchall()
for row in candidates:
    print(f"ID: {row[0][:8]}..., Screening: {row[1][:8]}..., Name: {row[2]}, File: {row[3]}")

print("\n=== Scores ===")
if candidates:
    candidate_id = candidates[0][0]
    c.execute("SELECT candidate_id, overall_score, rank, recommendation FROM scores WHERE candidate_id = ?", (candidate_id,))
    scores = c.fetchall()
    for row in scores:
        print(f"Candidate: {row[0][:8]}..., Score: {row[1]}, Rank: {row[2]}, Recommendation: {row[3]}")

conn.close()
