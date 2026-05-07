from nlp.embedding_engine import EmbeddingEngine

if __name__ == "__main__":
    engine = EmbeddingEngine()
    engine.build_or_update_index()