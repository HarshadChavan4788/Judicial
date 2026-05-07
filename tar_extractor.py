import os
import tarfile

BASE_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RAW_BASE_PATH = "/Users/harshuu/sc_judgments/data/tar"
EXTRACTION_BASE = os.path.join(BASE_PROJECT_DIR, "data", "raw_extracted")


class TarExtractionEngine:

    def __init__(self):
        os.makedirs(EXTRACTION_BASE, exist_ok=True)

    def extract_english_year(self, year):
        tar_path = os.path.join(
            RAW_BASE_PATH,
            f"year={year}",
            "english",
            "english.tar"
        )

        if not os.path.exists(tar_path):
            print(f"❌ english.tar not found for year {year}")
            return

        extraction_path = os.path.join(EXTRACTION_BASE, str(year))
        os.makedirs(extraction_path, exist_ok=True)

        print(f"📦 Extracting English judgments for {year}...")

        with tarfile.open(tar_path, "r") as tar:
            tar.extractall(extraction_path)

        print(f"✅ Extraction complete for {year}.")