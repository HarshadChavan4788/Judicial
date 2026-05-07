# ml/explainability_engine.py

import joblib
import numpy as np

MODEL_PATH = "models/outcome_model.pkl"
VECTORIZER_PATH = "models/outcome_vectorizer.pkl"


class ExplainabilityEngine:

    def __init__(self):

        try:
            self.model = joblib.load(MODEL_PATH)
            self.vectorizer = joblib.load(VECTORIZER_PATH)

        except Exception as e:
            raise Exception(f"Model loading failed: {e}")

    # ======================================================
    # EXPLAIN PREDICTION
    # ======================================================

    def explain(self, text, top_n=10):

        try:
            X = self.vectorizer.transform([text])
        except Exception as e:
            print("Vectorization failed:", e)
            return []

        feature_names = self.vectorizer.get_feature_names_out()

        # ---------------------------------------------
        # Check if model has coefficients
        # ---------------------------------------------

        if hasattr(self.model, "coef_"):

            coef = self.model.coef_

        elif hasattr(self.model, "base_estimator") and hasattr(self.model.base_estimator, "coef_"):

            coef = self.model.base_estimator.coef_

        else:

            print("Model does not support coefficient-based explanation.")
            return []

        results = []

        # ---------------------------------------------
        # Iterate classes
        # ---------------------------------------------

        for class_index, class_label in enumerate(self.model.classes_):

            class_coef = coef[class_index]

            top_indices = np.argsort(class_coef)[-top_n:]

            keywords = [feature_names[i] for i in top_indices]

            results.append({
                "class": class_label,
                "keywords": keywords[::-1]
            })

        return results