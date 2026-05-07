from ingestion.tar_extractor import TarExtractionEngine
from ingestion.pdf_extractor import PDFIngestionEngine
from nlp.embedding_engine import EmbeddingEngine


YEARS = [2020, 2021, 2022, 2023, 2024]


if __name__ == "__main__":

    # ==========================================
    # STEP 1 — TAR EXTRACTION
    # ==========================================

    print("\n===== TAR EXTRACTION =====\n")

    extractor = TarExtractionEngine()

    for year in YEARS:
        print(f"Extracting year {year}...")
        extractor.extract_english_year(year)

    # ==========================================
    # STEP 2 — PDF INGESTION
    # ==========================================

    print("\n===== PDF INGESTION =====\n")

    for year in YEARS:
        print(f"Ingesting year {year}...")
        engine = PDFIngestionEngine(year=year)
        engine.ingest()

    # ==========================================
    # STEP 3 — BUILD EMBEDDINGS
    # ==========================================

    print("\n===== BUILDING EMBEDDINGS =====\n")

    embedding_engine = EmbeddingEngine()

    # This depends on your implementation
    embedding_engine.build_or_update_index()

    print("\n🎉 FULL PIPELINE COMPLETED SUCCESSFULLY")