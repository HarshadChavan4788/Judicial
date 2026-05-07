import csv
import os
from services.db_service import DBService


def clean_text(value):
    """
    ✅ Clean text safely without removing valid summaries
    """

    if not value:
        return "No summary available"

    text = str(value).strip()

    # 🔥 Only remove REAL AI errors (strict match)
    if text.startswith("AI error") or text.startswith("⚠"):
        return "No summary available"

    return text.replace("\n", " ").replace("\r", " ")


def export_cases_to_csv():

    db = DBService()

    rows = db.fetch_all("""
        SELECT 
            case_number,
            year,
            petitioner,
            respondent,
            outcome,
            judges,
            ai_summary
        FROM cases
        WHERE case_number IS NOT NULL
    """)

    if not rows:
        print("❌ No data found for export")
        return None

    # 📂 Desktop export
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    export_folder = os.path.join(desktop, "exports")

    os.makedirs(export_folder, exist_ok=True)

    file_path = os.path.join(export_folder, "case_report.csv")

    with open(file_path, "w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)

        # HEADER
        writer.writerow([
            "Case Number",
            "Year",
            "Petitioner",
            "Respondent",
            "Outcome",
            "Judges",
            "AI Summary"
        ])

        for row in rows:

            if isinstance(row, dict):
                writer.writerow([
                    clean_text(row.get("case_number")),
                    clean_text(row.get("year")),
                    clean_text(row.get("petitioner")),
                    clean_text(row.get("respondent")),
                    clean_text(row.get("outcome")),
                    clean_text(row.get("judges")),
                    clean_text(row.get("ai_summary")),
                ])
            else:
                writer.writerow([
                    clean_text(row[0]),
                    clean_text(row[1]),
                    clean_text(row[2]),
                    clean_text(row[3]),
                    clean_text(row[4]),
                    clean_text(row[5]),
                    clean_text(row[6] if len(row) > 6 else ""),
                ])

    db.close()

    print("✅ CSV Exported Successfully!")
    print(f"📁 Location: {file_path}")

    return file_path