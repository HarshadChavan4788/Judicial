# ml/legal_classifier.py

import sqlite3
import pandas as pd
import joblib
import os
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline


DB_PATH = "database/judicial.db"
MODEL_PATH = "models/legal_classifier.pkl"


class LegalClassifier:

    # ======================================================
    # CHECK COLUMN EXISTS
    # ======================================================

    def column_exists(self, conn, table, column):

        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table})")

        columns = [row[1] for row in cursor.fetchall()]

        return column in columns

    # ======================================================
    # LOAD DATA
    # ======================================================

    def load_data(self):

        conn = sqlite3.connect(DB_PATH)

        if not self.column_exists(conn, "cases", "cluster_id"):

            raise Exception(
                "cluster_id column missing in cases table. "
                "Run clustering first."
            )

        df = pd.read_sql_query(
            """
            SELECT full_text, cluster_id
            FROM cases
            WHERE full_text IS NOT NULL
            """,
            conn
        )

        conn.close()

        df = df.dropna()

        # Limit size of text to reduce memory usage
        df["full_text"] = df["full_text"].astype(str).str[:5000]

        # Map clusters to legal categories
        cluster_map = {
            0: "Criminal",
            1: "Property",
            2: "Service",
            3: "Tax",
            4: "Arbitration",
            5: "Motor Insurance",
            6: "Land Acquisition"
        }

        df["category"] = df["cluster_id"].map(cluster_map)

        df = df[df["category"].notna()]

        print("📦 Total samples:", len(df))

        if len(df) < 20:
            raise Exception("Dataset too small for training.")

        return df

    # ======================================================
    # CLEAN TEXT
    # ======================================================

    def clean_text(self, text):

        if not isinstance(text, str):
            return ""

        text = text.lower()
        text = re.sub(r"\d+", "", text)
        text = re.sub(r"[^\w\s]", "", text)

        return text

    # ======================================================
    # TRAIN MODEL
    # ======================================================

    def train(self):

        df = self.load_data()

        df["full_text"] = df["full_text"].apply(self.clean_text)

        X = df["full_text"]
        y = df["category"]

        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(
                max_features=30000,
                ngram_range=(1, 2),
                stop_words="english",
                min_df=3
            )),
            ("clf", LinearSVC(class_weight="balanced"))
        ])

        # Safe split (avoid crash if classes too small)
        try:

            X_train, X_test, y_train, y_test = train_test_split(
                X,
                y,
                test_size=0.2,
                random_state=42,
                stratify=y
            )

        except ValueError:

            X_train, X_test, y_train, y_test = train_test_split(
                X,
                y,
                test_size=0.2,
                random_state=42
            )

        print("🔬 Training classifier...")

        pipeline.fit(X_train, y_train)

        preds = pipeline.predict(X_test)

        print("\n📊 Legal Classification Report\n")
        print(classification_report(y_test, preds))

        os.makedirs("models", exist_ok=True)

        joblib.dump(pipeline, MODEL_PATH)

        print("✅ Legal Classifier saved at:", MODEL_PATH)


# ======================================================
# RUN TRAINING
# ======================================================

if __name__ == "__main__":

    model = LegalClassifier()
    model.train()