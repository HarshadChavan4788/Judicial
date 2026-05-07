# ml/outcome_prediction.py

import os
import joblib
import re

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


class OutcomePredictionModel:

    def __init__(self, model_path="ml/models/legal_outcome_model.pkl"):

        self.model_path = model_path
        self.model = self._load_or_create_model()

    # ======================================================
    # LOAD MODEL OR CREATE DEFAULT
    # ======================================================

    def _load_or_create_model(self):

        try:

            if os.path.exists(self.model_path):

                return joblib.load(self.model_path)

        except Exception as e:

            print("⚠ Model loading failed:", e)

        print("⚠ Model not found. Creating basic model...")

        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(
                stop_words="english",
                max_features=20000
            )),
            ("clf", LogisticRegression(max_iter=2000))
        ])

        # Minimal dummy training data
        X_train = [
            "strong evidence cctv weapon recovery grievous injury",
            "no evidence contradictions benefit of doubt",
            "minor injuries partial proof",
        ]

        y_train = [
            "Allowed",
            "Dismissed",
            "Partially Allowed"
        ]

        pipeline.fit(X_train, y_train)

        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)

        joblib.dump(pipeline, self.model_path)

        return pipeline

    # ======================================================
    # TEXT CLEANING
    # ======================================================

    def clean_text(self, text):

        if not isinstance(text, str):
            return ""

        text = text.lower()

        text = re.sub(r"\d+", "", text)
        text = re.sub(r"[^\w\s]", "", text)

        return text[:5000]  # limit length

    # ======================================================
    # PREDICT OUTCOME
    # ======================================================

    def predict(self, text):

        text = self.clean_text(text)

        try:

            prediction = self.model.predict([text])[0]

            return prediction

        except Exception as e:

            print("Prediction failed:", e)

            return "Unknown"

    # ======================================================
    # PREDICT PROBABILITIES
    # ======================================================

    def predict_proba(self, text):

        text = self.clean_text(text)

        try:

            probabilities = self.model.predict_proba([text])[0]

            classes = self.model.classes_

            return dict(zip(classes, probabilities))

        except Exception as e:

            print("Probability prediction failed:", e)

            return {
                "Allowed": 0.33,
                "Dismissed": 0.33,
                "Partially Allowed": 0.34
            }