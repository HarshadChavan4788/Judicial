# ml/outcome_predictor.py

import sqlite3
import joblib
import pandas as pd
import os
import re

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer


DB_PATH = "database/judicial.db"

MODEL_PATH = "ml/models/outcome_model.pkl"
VECTORIZER_PATH = "ml/models/outcome_vectorizer.pkl"


class OutcomePredictor:

    def __init__(self):

        self.model = None
        self.vectorizer = None

        if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):

            try:

                self.model = joblib.load(MODEL_PATH)
                self.vectorizer = joblib.load(VECTORIZER_PATH)

            except Exception as e:

                print("⚠ Model loading failed:", e)

    # -------------------------------------------------------
    # TEXT CLEANING
    # -------------------------------------------------------

    def clean_text(self, text):

        if not isinstance(text, str):
            return ""

        text = text.lower()

        text = re.sub(r"\d+", "", text)
        text = re.sub(r"[^\w\s]", "", text)

        return text[:5000]  # limit length

    # -------------------------------------------------------
    # LOAD DATA
    # -------------------------------------------------------

    def load_data(self):

        conn = sqlite3.connect(DB_PATH)

        df = pd.read_sql_query(
            """
            SELECT full_text, outcome
            FROM cases
            WHERE outcome IS NOT NULL
            AND outcome != 'Unknown'
            """,
            conn
        )

        conn.close()

        df = df.dropna()

        df["full_text"] = df["full_text"].astype(str)

        df = df[df["full_text"].str.len() > 200]

        print(f"\n📦 Total training samples (cleaned): {len(df)}")

        return df

    # -------------------------------------------------------
    # TRAIN MODEL
    # -------------------------------------------------------

    def train(self):

        df = self.load_data()

        df["full_text"] = df["full_text"].apply(self.clean_text)

        X_text = df["full_text"]
        y = df["outcome"]

        vectorizer = TfidfVectorizer(
            max_features=30000,
            ngram_range=(1, 2),
            stop_words="english"
        )

        X = vectorizer.fit_transform(X_text)

        # Safe train-test split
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

        model = LogisticRegression(
            max_iter=3000,
            class_weight="balanced",
            solver="liblinear"
        )

        print("🔬 Training outcome prediction model...")

        model.fit(X_train, y_train)

        preds = model.predict(X_test)

        print("\n📊 Outcome Prediction Report\n")

        print(classification_report(y_test, preds))

        print("\n📊 Confusion Matrix\n")

        print(confusion_matrix(y_test, preds))

        os.makedirs("ml/models", exist_ok=True)

        joblib.dump(model, MODEL_PATH)
        joblib.dump(vectorizer, VECTORIZER_PATH)

        print("✅ Outcome Prediction Model Saved.")

        self.model = model
        self.vectorizer = vectorizer

    # -------------------------------------------------------
    # PREDICT CLASS
    # -------------------------------------------------------

    def predict(self, text):

        if not self.model or not self.vectorizer:
            raise Exception("Model not trained.")

        text = self.clean_text(text)

        X = self.vectorizer.transform([text])

        prediction = self.model.predict(X)[0]

        return prediction

    # -------------------------------------------------------
    # PREDICT PROBABILITIES
    # -------------------------------------------------------

    def predict_proba(self, text):

        if not self.model or not self.vectorizer:
            raise Exception("Model not trained.")

        text = self.clean_text(text)

        X = self.vectorizer.transform([text])

        probs = self.model.predict_proba(X)[0]

        labels = self.model.classes_

        result = {}

        for label, prob in zip(labels, probs):

            result[label] = float(prob)

        return result


# -------------------------------------------------------
# TRAIN MODEL
# -------------------------------------------------------

if __name__ == "__main__":

    predictor = OutcomePredictor()
    predictor.train()