# analytics/cluster_interpreter.py

import sqlite3
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import defaultdict

DATABASE_PATH = "database/judicial.db"


class ClusterInterpreter:

    def __init__(self):

        try:
            self.conn = sqlite3.connect(DATABASE_PATH)
            self.cursor = self.conn.cursor()
        except Exception as e:
            raise Exception(f"Database connection failed: {e}")

    # ======================================================
    # CHECK TABLE EXISTS
    # ======================================================

    def table_exists(self, table):

        self.cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name=?
        """, (table,))

        return self.cursor.fetchone() is not None

    # ======================================================
    # CHECK COLUMN EXISTS
    # ======================================================

    def column_exists(self, table, column):

        if not self.table_exists(table):
            return False

        self.cursor.execute(f"PRAGMA table_info({table})")

        columns = [row[1] for row in self.cursor.fetchall()]

        return column in columns

    # ======================================================
    # FETCH CLUSTER TEXTS
    # ======================================================

    def fetch_cluster_texts(self):

        if not self.table_exists("cases"):

            print("⚠ cases table not found.")
            return {}

        if not self.column_exists("cases", "cluster_id"):

            print("⚠ cluster_id column not found in cases table.")
            print("Cluster interpretation skipped.")

            return {}

        try:

            self.cursor.execute(
                """
                SELECT cluster_id, full_text
                FROM cases
                WHERE cluster_id IS NOT NULL
                """
            )

            rows = self.cursor.fetchall()

        except Exception as e:

            print("Database query failed:", e)
            return {}

        cluster_texts = defaultdict(list)

        for cluster_id, text in rows:

            if text:

                # limit text size to avoid memory issues
                cluster_texts[cluster_id].append(text[:3000])

        return cluster_texts

    # ======================================================
    # EXTRACT KEYWORDS
    # ======================================================

    def extract_keywords(self, cluster_texts, top_n=10):

        if not cluster_texts:

            print("No cluster data available.")
            return

        for cluster_id, texts in cluster_texts.items():

            if len(texts) < 2:
                continue

            print(f"\n🔹 Cluster {cluster_id} (Total cases: {len(texts)})")

            try:

                vectorizer = TfidfVectorizer(
                    stop_words="english",
                    max_features=2000
                )

                X = vectorizer.fit_transform(texts)

                mean_tfidf = X.mean(axis=0).A1
                terms = vectorizer.get_feature_names_out()

                top_indices = mean_tfidf.argsort()[-top_n:][::-1]

                top_keywords = [terms[i] for i in top_indices]

                print("Top Keywords:", ", ".join(top_keywords))

            except Exception as e:

                print(f"Cluster {cluster_id} processing failed:", e)

    # ======================================================
    # RUN PIPELINE
    # ======================================================

    def run(self):

        print("Running cluster interpretation...")

        cluster_texts = self.fetch_cluster_texts()

        self.extract_keywords(cluster_texts)

        if self.conn:
            self.conn.close()

        print("\n✅ Cluster interpretation completed.")