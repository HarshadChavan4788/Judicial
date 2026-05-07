import os
import pdfplumber
import re
from tqdm import tqdm
from database.db_manager import DatabaseManager


BASE_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRACTED_BASE = os.path.join(BASE_PROJECT_DIR, "data", "raw_extracted")


class PDFIngestionEngine:

    def __init__(self, year):
        self.year = year
        self.year_path = os.path.join(EXTRACTED_BASE, str(year))
        self.db = DatabaseManager()
        self.db.initialize_database()

    # ==========================================
    # EXTRACT TEXT
    # ==========================================
    def extract_text_from_pdf(self, pdf_path):
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text.strip()
        except Exception as e:
            print(f"❌ Error reading {pdf_path}: {e}")
            return None

    # ==========================================
    # CLEAN TEXT
    # ==========================================
    def clean_text(self, text):
        text = text.replace("\n", " ")
        return " ".join(text.split())

    # ==========================================
    # 🔥 EXTRACT PARTIES (ROBUST)
    # ==========================================
    def extract_parties(self, text):

        try:
            text = text.replace("\n", " ")

            patterns = [
                r"([A-Z][A-Za-z0-9 .,&()-]+)\s+v(?:s\.?|\.?)\s+([A-Z][A-Za-z0-9 .,&()-]+)",
                r"([A-Z][A-Za-z0-9 .,&()-]+)\s+VERSUS\s+([A-Z][A-Za-z0-9 .,&()-]+)"
            ]

            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return (
                        match.group(1).strip()[:120],
                        match.group(2).strip()[:120]
                    )

            return "Unknown", "Unknown"

        except:
            return "Unknown", "Unknown"

    # ==========================================
    # 🔥 EXTRACT JUDGES (CLEANED)
    # ==========================================
    def extract_judges(self, text):

        try:
            text = text.replace("\n", " ")

            pattern = r"HON'?BLE\s+(?:MR\.?|MS\.?)?\s*JUSTICE\s+[A-Z ]+"
            matches = re.findall(pattern, text, re.IGNORECASE)

            if matches:
                unique = list(set([m.strip() for m in matches]))
                return ", ".join(unique)[:300]

            return "Unknown"

        except:
            return "Unknown"

    # ==========================================
    # 🔥 EXTRACT COURT
    # ==========================================
    def extract_court(self, text):

        text = text.upper()

        if "SUPREME COURT" in text:
            return "Supreme Court"
        elif "HIGH COURT" in text:
            return "High Court"

        return "Unknown"

    # ==========================================
    # 🔥 EXTRACT CITATIONS (IMPROVED)
    # ==========================================
    def extract_citations(self, text):

        try:
            scc = re.findall(r"\(\d{4}\)\s+\d+\s+SCC\s+\d+", text)
            air = re.findall(r"AIR\s+\d{4}\s+SC\s+\d+", text)

            return list(set(scc + air))[:20]

        except:
            return []

    # ==========================================
    # 🔥 OUTCOME DETECTION (SMART)
    # ==========================================
    def detect_outcome(self, text):

        text = text.lower()

        if "allowed" in text:
            if "partly" in text or "partially" in text:
                return "Partially Allowed"
            return "Allowed"

        elif "dismissed" in text:
            return "Dismissed"

        elif "disposed" in text:
            return "Disposed"

        return "Unknown"

    # ==========================================
    # CHECK EXISTING
    # ==========================================
    def case_exists(self, case_number):
        query = "SELECT id FROM cases WHERE case_number = ?"
        self.db.cursor.execute(query, (case_number,))
        return self.db.cursor.fetchone() is not None

    # ==========================================
    # 🔥 INGESTION (FINAL)
    # ==========================================
    def ingest(self):

        if not os.path.exists(self.year_path):
            print(f"❌ Year folder not found: {self.year_path}")
            return

        pdf_files = [
            f for f in os.listdir(self.year_path)
            if f.lower().endswith(".pdf")
        ]

        print(f"📂 Found {len(pdf_files)} PDFs for year {self.year}")

        for pdf_file in tqdm(pdf_files, desc=f"Ingesting {self.year}"):

            case_number = pdf_file.replace(".pdf", "")

            if self.case_exists(case_number):
                continue

            pdf_path = os.path.join(self.year_path, pdf_file)

            text = self.extract_text_from_pdf(pdf_path)

            if not text or len(text) < 200:
                continue

            clean = self.clean_text(text)

            # 🔥 EXTRACTION
            petitioner, respondent = self.extract_parties(text)
            judges = self.extract_judges(text)
            court = self.extract_court(text)
            outcome = self.detect_outcome(clean)
            citations = self.extract_citations(text)

            # 🔥 SAFE DEFAULTS
            petitioner = petitioner or "Unknown"
            respondent = respondent or "Unknown"
            judges = judges or "Unknown"
            court = court or "Unknown"

            # 🔥 SUMMARY
            words = clean.split()
            summary = " ".join(words[:120]) if words else "No summary available"

            # 🔥 INSERT CASE
            self.db.execute("""
                INSERT INTO cases
                (case_number, year, judgment_date, bench, judges,
                 petitioner, respondent, outcome, full_text, summary,
                 disposal_time, cluster_id, pdf_path, court)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                case_number,
                self.year,
                None,
                None,
                judges,
                petitioner,
                respondent,
                outcome,
                clean,
                summary,
                None,
                0,
                pdf_path,
                court
            ))

            case_id = self.db.cursor.lastrowid

            # 🔥 INSERT CITATIONS
            for cite in citations:
                self.db.execute(
                    "INSERT INTO citations (source_case_id, cited_case) VALUES (?, ?)",
                    (case_id, cite)
                )

        self.db.close()

        print(f"🎉 Ingestion completed for {self.year}")