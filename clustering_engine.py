# ml/clustering_engine.py

import os
import numpy as np
import faiss
from sklearn.cluster import KMeans

from database.db_manager import DatabaseManager
from config import FAISS_INDEX_PATH

CASE_ID_PATH = os.path.join("embeddings", "case_ids.npy")


class ClusteringEngine:

    def __init__(self, n_clusters=8):

        self.n_clusters = n_clusters
        self.db = DatabaseManager()

        if not os.path.exists(FAISS_INDEX_PATH):
            raise Exception("FAISS index not found. Build embeddings first.")

        if not os.path.exists(CASE_ID_PATH):
            raise Exception("case_ids.npy not found.")

        self.index = faiss.read_index(FAISS_INDEX_PATH)
        self.case_ids = np.load(CASE_ID_PATH)

        self.ensure_cluster_column()

    # ======================================================
    # ENSURE CLUSTER COLUMN EXISTS
    # ======================================================

    def ensure_cluster_column(self):

        cursor = self.db.cursor

        cursor.execute("PRAGMA table_info(cases)")
        columns = [row[1] for row in cursor.fetchall()]

        if "cluster_id" not in columns:

            print("⚠ cluster_id column missing. Creating column...")

            cursor.execute(
                "ALTER TABLE cases ADD COLUMN cluster_id INTEGER"
            )

            self.db.conn.commit()

            print("✅ cluster_id column created.")

    # ======================================================
    # EXTRACT VECTORS FROM FAISS
    # ======================================================

    def extract_vectors(self):

        total_vectors = self.index.ntotal

        if total_vectors == 0:
            raise Exception("FAISS index is empty.")

        try:
            vectors = self.index.reconstruct_n(0, total_vectors)
        except Exception:
            raise Exception(
                "FAISS index does not support reconstruct_n(). "
                "Use a Flat index or store vectors separately."
            )

        return np.array(vectors)

    # ======================================================
    # PERFORM CLUSTERING
    # ======================================================

    def perform_clustering(self):

        print("🔎 Extracting vectors from FAISS index...")

        vectors = self.extract_vectors()

        if len(vectors) < self.n_clusters:

            print(
                f"⚠ Only {len(vectors)} vectors available. "
                f"Reducing clusters to {len(vectors)}."
            )

            self.n_clusters = len(vectors)

        print(f"🔬 Performing KMeans clustering (k={self.n_clusters})...")

        kmeans = KMeans(
            n_clusters=self.n_clusters,
            random_state=42,
            n_init=10
        )

        cluster_labels = kmeans.fit_predict(vectors)

        print("💾 Updating database with cluster labels...")

        for case_id, cluster_id in zip(self.case_ids, cluster_labels):

            self.db.cursor.execute(
                "UPDATE cases SET cluster_id = ? WHERE id = ?",
                (int(cluster_id), int(case_id))
            )

        self.db.conn.commit()
        self.db.close()

        print("✅ Clustering completed successfully.")