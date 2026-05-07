import re
from services.db_service import DBService


# ==========================================
# CLEAN TEXT (IMPORTANT)
# ==========================================
def clean_text(text):

    if not text:
        return None

    # remove legal noise
    text = re.sub(r'\b(S\.?C\.?R\.?|CIVIL APPEAL|CRIMINAL APPEAL)\b', '', text)
    text = re.sub(r'\bANR\.?|ORS\.?|AND ORS\.?|ETC\.?\b', '', text)

    # remove standalone A
    text = re.sub(r'\bA\b', '', text)

    # remove extra symbols
    text = re.sub(r'[^A-Z\s]', ' ', text)

    # normalize spaces
    text = re.sub(r'\s+', ' ', text).strip()

    # convert to Title Case (🔥 makes UI beautiful)
    text = text.title()

    return text


# ==========================================
# EXTRACT CASE TITLE
# ==========================================
def extract_case_title(text):

    if not text:
        return None, None

    match = re.search(
        r'([A-Z][A-Z\s@\.]{5,})\s+v\.?\s+([A-Z][A-Z\s@\.]{5,})',
        text
    )

    if match:
        petitioner = clean_text(match.group(1))
        respondent = clean_text(match.group(2))

        return petitioner[:80], respondent[:80]

    return None, None


# ==========================================
# EXTRACT JUDGES (IMPROVED)
# ==========================================
def extract_judges(text):

    if not text:
        return None

    matches = re.findall(r'\[(.*?)\]', text)

    for m in matches:
        if "J" in m:
            return clean_text(m[:150])

    match = re.search(r'JUSTICE\s+([A-Z\s\.]+)', text)

    if match:
        return clean_text(match.group(1))

    return None


# ==========================================
# UPDATE DATABASE
# ==========================================
def update_metadata():

    db = DBService()

    rows = db.fetch_all("""
        SELECT id, full_text
        FROM cases
        WHERE petitioner IS NULL 
           OR respondent IS NULL
           OR judges IS NULL
    """)

    print(f"🔍 Updating metadata for {len(rows)} cases...\n")

    for i, row in enumerate(rows):

        case_id = row[0]
        text = row[1]

        petitioner, respondent = extract_case_title(text)
        judges = extract_judges(text)

        db.execute("""
            UPDATE cases
            SET petitioner = ?, respondent = ?, judges = ?
            WHERE id = ?
        """, (petitioner, respondent, judges, case_id))

        if i % 50 == 0:
            print(f"✅ {i}/{len(rows)} done", flush=True)

    db.close()

    print("\n🎉 Metadata cleaned & updated successfully!")


# ==========================================
# RUN
# ==========================================
if __name__ == "__main__":
    update_metadata()