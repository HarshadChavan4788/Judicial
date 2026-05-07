import os
import math
import pandas as pd

from services.db_service import DBService

# ===============================
# CONFIG
# ===============================
BATCH_SIZE = 100

# Desktop path (Mac)
DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "case_exports")

# Create folder
os.makedirs(DESKTOP_PATH, exist_ok=True)

# ===============================
# FETCH DATA (WITH SUMMARY)
# ===============================
db = DBService()

rows = db.fetch_all("""
SELECT id, full_text, ai_summary
FROM cases
""")

if not rows:
    print("❌ No data found")
    exit()

print(f"✅ Total cases: {len(rows)}")

# ===============================
# SPLIT INTO BATCHES
# ===============================
total_batches = math.ceil(len(rows) / BATCH_SIZE)

for i in range(total_batches):

    batch = rows[i * BATCH_SIZE:(i + 1) * BATCH_SIZE]

    data = []

    for row in batch:

        # 🔥 CLEAN SUMMARY
        summary = row.get("ai_summary")

        if not summary or "AI error" in str(summary):
            summary = "Summary not available"

        data.append({
            "id": row.get("id"),
            "full_text": row.get("full_text") or "",
            "ai_summary": summary
        })

    df = pd.DataFrame(data)

    file_path = os.path.join(
        DESKTOP_PATH,
        f"cases_batch_{i + 1}.csv"
    )

    df.to_csv(file_path, index=False)

    print(f"✅ Saved batch {i + 1}/{total_batches}: {file_path}")

print("🎉 All batches exported successfully!")