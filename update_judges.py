import re
from services.db_service import DBService


def extract_judges(text):
    if not text:
        return None

    # Extract judges inside [ ... ]
    matches = re.findall(r'\[(.*?)\]', text)

    if matches:
        return matches[0][:200]

    # fallback pattern
    match = re.search(r'JUSTICE\s+([A-Z\s\.]+)', text)

    if match:
        return match.group(1)[:100]

    return None


def update_judges():

    db = DBService()

    rows = db.fetch_all("""
        SELECT id, full_text
        FROM cases
        WHERE judges IS NULL
    """)

    print(f"🔍 Updating judges for {len(rows)} cases...\n")

    for i, row in enumerate(rows):

        case_id = row[0]
        text = row[1]

        judges = extract_judges(text)

        if judges:
            db.execute("""
                UPDATE cases
                SET judges = ?
                WHERE id = ?
            """, (judges, case_id))

        if i % 50 == 0:
            print(f"✅ Processed {i}/{len(rows)}", flush=True)

    db.close()

    print("\n🎉 Judges updated successfully!")


if __name__ == "__main__":
    update_judges()