import os
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from services.db_service import DBService
from config import FAISS_INDEX_PATH

CASE_ID_PATH = os.path.join("embeddings", "case_ids.npy")


class EmbeddingEngine:

    def __init__(self):

        print("🔥 EmbeddingEngine initialized")

        os.environ["TOKENIZERS_PARALLELISM"] = "false"
        os.environ["OMP_NUM_THREADS"] = "1"

        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.dimension = 384
        self.index = None
        self.case_ids = []

    # ======================================
    # BUILD INDEX
    # ======================================
    def build_or_update_index(self):

        print("🚀 STARTING EMBEDDING PROCESS")

        db = DBService()

        rows = db.fetch_all("""
            SELECT id, full_text
            FROM cases
            WHERE full_text IS NOT NULL
        """)

        if not rows:
            print("⚠ No cases found.")
            return

        texts = []
        ids = []

        for row in rows:
            case_id = row["id"]
            text = row["full_text"]

            if text and len(text) > 100:
                texts.append(text[:1000])
                ids.append(case_id)

        if not texts:
            print("❌ No valid texts found.")
            return

        embeddings = self.model.encode(texts, convert_to_numpy=True)

        embeddings = np.array(embeddings).astype("float32")

        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(embeddings)

        os.makedirs(os.path.dirname(FAISS_INDEX_PATH), exist_ok=True)
        faiss.write_index(self.index, FAISS_INDEX_PATH)

        os.makedirs("embeddings", exist_ok=True)
        np.save(CASE_ID_PATH, np.array(ids))

        db.close()

        print("🎉 EMBEDDING COMPLETED SUCCESSFULLY")

    # ======================================
    # LOAD INDEX
    # ======================================
    def load_index(self):

        if self.index is not None:
            return

        if not os.path.exists(FAISS_INDEX_PATH):
            raise Exception("❌ FAISS index not found. Run embedding build first.")

        if not os.path.exists(CASE_ID_PATH):
            raise Exception("❌ Case ID file missing.")

        self.index = faiss.read_index(FAISS_INDEX_PATH)
        self.case_ids = list(np.load(CASE_ID_PATH))

    # ======================================
    # CLEAN TEXT
    # ======================================
    def clean_text(self, text):

        if not text:
            return "Unknown"

        text = str(text)

        remove_words = ["S.C.R.", "ANR.", "ORS.", "AND ORS.", "ANR"]

        for word in remove_words:
            text = text.replace(word, "")

        return " ".join(text.split())

    # ======================================
    # 🔥 FINAL SEARCH (FULLY FIXED)
    # ======================================
    def search(self, query_text, top_k=10, year=None, outcome=None):

        if not query_text:
            return []

        db = DBService()

        try:
            query_vec = self.model.encode(query_text)
        except Exception as e:
            print("Embedding error:", e)
            return []

        query_vec = np.array(query_vec).astype("float32")

        results = []

        # ==================================================
        # 🔥 CASE 1: FILTER APPLIED → DB FIRST (IMPORTANT)
        # ==================================================
        if year or outcome:

            query = """
                SELECT 
                    id,
                    case_number,
                    summary,
                    pdf_path,
                    petitioner,
                    respondent,
                    judges,
                    outcome,
                    year,
                    court,
                    full_text
                FROM cases
                WHERE full_text IS NOT NULL
            """

            params = []

            if year:
                query += " AND year = ?"
                params.append(int(year))

            if outcome:
                query += " AND outcome = ?"
                params.append(outcome)

            rows = db.fetch_all(query, tuple(params))

            for row in rows:

                text = (row.get("full_text") or "")[:1000]

                try:
                    vec = self.model.encode(text)
                except:
                    continue

                vec = np.array(vec).astype("float32")

                # cosine-like similarity using L2
                distance = np.linalg.norm(query_vec - vec)
                score = float(1 / (1 + distance))
                score = round(score * 100, 2)

                petitioner = self.clean_text(row.get("petitioner"))
                respondent = self.clean_text(row.get("respondent"))
                judges = self.clean_text(row.get("judges"))

                results.append({
                    "case_id": row["id"],
                    "case_number": row.get("case_number"),
                    "case_title": f"{petitioner} vs {respondent}",
                    "summary": row.get("summary"),
                    "pdf_path": row.get("pdf_path"),
                    "judges": judges,
                    "outcome": row.get("outcome"),
                    "year": row.get("year"),
                    "court": row.get("court"),
                    "score": score
                })

        # ==================================================
        # 🔥 CASE 2: NO FILTER → FAISS FAST SEARCH
        # ==================================================
        else:

            self.load_index()

            try:
                query_vec_faiss = np.array([query_vec]).astype("float32")
                distances, indices = self.index.search(query_vec_faiss, 50)
            except Exception as e:
                print("FAISS error:", e)
                return []

            for i, idx in enumerate(indices[0]):

                if idx < 0 or idx >= len(self.case_ids):
                    continue

                case_id = int(self.case_ids[idx])

                row = db.fetch_one("""
                    SELECT 
                        id,
                        case_number,
                        summary,
                        pdf_path,
                        petitioner,
                        respondent,
                        judges,
                        outcome,
                        year,
                        court
                    FROM cases
                    WHERE id = ?
                """, (case_id,))

                if not row:
                    continue

                petitioner = self.clean_text(row.get("petitioner"))
                respondent = self.clean_text(row.get("respondent"))
                judges = self.clean_text(row.get("judges"))

                distance = distances[0][i]
                score = float(1 / (1 + distance))
                score = round(score * 100, 2)

                results.append({
                    "case_id": case_id,
                    "case_number": row.get("case_number"),
                    "case_title": f"{petitioner} vs {respondent}",
                    "summary": row.get("summary"),
                    "pdf_path": row.get("pdf_path"),
                    "judges": judges,
                    "outcome": row.get("outcome"),
                    "year": row.get("year"),
                    "court": row.get("court"),
                    "score": score
                })

        db.close()

        # FINAL SORT
        results = sorted(results, key=lambda x: x["score"], reverse=True)

        return results[:top_k]