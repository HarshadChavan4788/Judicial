from ingestion.tar_extractor import TarExtractionEngine
from ingestion.pdf_extractor import PDFIngestionEngine
from nlp.embedding_engine import EmbeddingEngine

YEARS = [2020, 2021, 2022, 2023, 2024, 2025]


def main():

    # =========================================
    # STEP 1 — TAR EXTRACTION
    # =========================================
    print("\n===== EXTRACTION PHASE =====\n")

    extractor = TarExtractionEngine()

    for year in YEARS:
        print(f"\nExtracting year {year}...")
        extractor.extract_english_year(year)

    # =========================================
    # STEP 2 — PDF INGESTION
    # =========================================
    print("\n===== INGESTION PHASE =====\n")

    for year in YEARS:
        print(f"\nIngesting year {year}...")
        engine = PDFIngestionEngine(year=year)
        engine.ingest()

    # =========================================
    # STEP 3 — BUILD EMBEDDINGS
    # =========================================
    print("\n===== EMBEDDING PHASE =====\n")

    embedding_engine = EmbeddingEngine()

    # This assumes embeddings are rebuilt
    embedding_engine.build_or_update_index()

    print("\n🎉 FULL PIPELINE COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()