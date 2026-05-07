import json
from services.db_service import DBService

# ===============================
# INIT DB
# ===============================
db = DBService()

file_path = "/Users/harshuu/Desktop/ai_summaries_batch.json"

# ===============================
# LOAD JSON (CORRECT WAY)
# ===============================
try:
    with open(file_path, "r") as f:
        data = json.load(f)
except Exception as e:
    print(f"❌ Failed to load JSON: {e}")
    exit()

print(f"🔎 Found {len(data)} entries")

updated = 0
skipped = 0

# ===============================
# UPDATE DB
# ===============================
for item in data:

    try:
        case_id = int(item.get("id"))
        summary = item.get("ai_summary", "").strip()

        if not summary:
            skipped += 1
            continue

        db.execute(
            "UPDATE cases SET ai_summary = ? WHERE id = ?",
            (summary, case_id)
        )

        updated += 1

        # 🔥 progress log
        if updated % 100 == 0:
            print(f"✅ Updated {updated} cases")

    except Exception as e:
        print(f"⚠ Skipped ID {item.get('id')}: {e}")
        skipped += 1

# ===============================
# DONE
# ===============================
print("\n🎉 DONE!")
print(f"✅ Updated: {updated}")
print(f"⚠ Skipped: {skipped}")
