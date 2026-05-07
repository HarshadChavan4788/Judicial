# ml/judge_extractor.py

import re
from database.db_manager import DatabaseManager


class JudgeExtractor:

    def __init__(self):
        self.db = DatabaseManager()

    # -----------------------------------------------------
    # 🔥 CLEAN NAME
    # -----------------------------------------------------
    def clean_name(self, name):

        if not name:
            return None

        name = name.strip()

        name = re.sub(
            r"\b(delivered|for|and|who|has|jj\.?|bench)\b.*",
            "",
            name,
            flags=re.IGNORECASE
        )

        name = " ".join(name.split())

        return name

    # -----------------------------------------------------
    # 🔥 EXTRACT JUDGES (FIXED INDENTATION ✅)
    # -----------------------------------------------------
    def extract_judges_from_text(self, text):

        if not text or not isinstance(text, str):
            return None

        text = text[:10000]

        patterns = [

            # HON'BLE JUSTICE
            r"Hon'?ble\s+(?:Mr\.?|Ms\.?|Mrs\.?)?\s*Justice\s+[A-Z][A-Za-z\.\s]{2,80}",

            # JUSTICE
            r"Justice\s+[A-Z][A-Za-z\.\s]{2,80}",

            # CORAM
            r"Coram\s*:\s*([A-Z][A-Za-z\s\.,&]+)",

            # BEFORE
            r"Before\s*:\s*([A-Z][A-Za-z\s\.,&]+)",

            # PRESENT
            r"Present\s*:\s*([A-Z][A-Za-z\s\.,&]+)",

            # INITIAL FORMAT (A.B. SHARMA, J.)
            r"[A-Z][A-Za-z\.]+\s+[A-Z][A-Za-z\.]+,\s*J\.?"
        ]

        judges = set()

        for pattern in patterns:

            matches = re.findall(pattern, text, re.IGNORECASE)

            for match in matches:

                if isinstance(match, tuple):
                    match = match[0]

                parts = re.split(r",|and|&", match)

                for part in parts:

                    name = self.clean_name(part)

                    if name and len(name) > 5:
                        judges.add(name)

        if not judges:
            return None

        return ", ".join(sorted(judges))

    # -----------------------------------------------------
    # 🔥 UPDATE DATABASE
    # -----------------------------------------------------
    def update_database_with_judges(self):

        self.db.cursor.execute("""
            SELECT id, full_text
            FROM cases
        """)

        cases = self.db.cursor.fetchall()

        print(f"🔎 Extracting judges for {len(cases)} cases...")

        updated = 0
        skipped = 0

        for case_id, text in cases:

            try:
                judges = self.extract_judges_from_text(text)

                if not judges or judges.lower() == "unknown":
                    skipped += 1
                    continue

                self.db.cursor.execute(
                    "UPDATE cases SET judges = ? WHERE id = ?",
                    (judges, case_id)
                )

                updated += 1

            except Exception as e:
                print(f"❌ Error in case {case_id}: {e}")
                continue

        self.db.conn.commit()
        self.db.close()

        print(f"✅ Updated: {updated}")
        print(f"⚠ Skipped: {skipped}")


# -----------------------------------------------------
# 🔥 RUN DIRECTLY
# -----------------------------------------------------
if __name__ == "__main__":
    extractor = JudgeExtractor()
    extractor.update_database_with_judges()