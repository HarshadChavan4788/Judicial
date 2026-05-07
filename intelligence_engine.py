from ml.outcome_prediction import OutcomePredictionModel


class IntelligenceEngine:

    def __init__(self):

        try:
            self.legal_model = OutcomePredictionModel()
        except Exception as e:
            print("Model loading failed:", e)
            self.legal_model = None

    # ======================================================
    # ANALYZE CASE TEXT
    # ======================================================

    def analyze(self, text):

        default_probs = {
            "Allowed": 0.33,
            "Dismissed": 0.33,
            "Partially Allowed": 0.34
        }

        if not text or not isinstance(text, str):

            return {
                "legal_category": "unknown",
                "prediction": "unknown",
                "probabilities": default_probs,
                "outcome_probabilities": default_probs,
                "confidence": 0.33,
                "confidence_level": "Low"
            }

        if self.legal_model is None:

            return {
                "legal_category": "unknown",
                "prediction": "unknown",
                "probabilities": default_probs,
                "outcome_probabilities": default_probs,
                "confidence": 0.33,
                "confidence_level": "Low"
            }

        try:

            prediction = self.legal_model.predict(text)
            probabilities = self.legal_model.predict_proba(text)

            probs_clean = {
                "Allowed": probabilities.get("Allowed",
                            probabilities.get("allowed", 0.0)),

                "Dismissed": probabilities.get("Dismissed",
                              probabilities.get("dismissed", 0.0)),

                "Partially Allowed": probabilities.get("Partially Allowed",
                                       probabilities.get("partial", 0.0))
            }

            total = sum(probs_clean.values())

            if total > 0:
                probs_clean = {k: v / total for k, v in probs_clean.items()}
            else:
                probs_clean = default_probs

            confidence = max(probs_clean.values())

            if confidence >= 0.75:
                confidence_level = "High"
            elif confidence >= 0.50:
                confidence_level = "Moderate"
            else:
                confidence_level = "Low"

            return {
                "legal_category": prediction,
                "prediction": prediction,
                "probabilities": probs_clean,
                "outcome_probabilities": probs_clean,
                "confidence": confidence,
                "confidence_level": confidence_level
            }

        except Exception as e:

            print("Prediction Error:", e)

            return {
                "legal_category": "unknown",
                "prediction": "unknown",
                "probabilities": default_probs,
                "outcome_probabilities": default_probs,
                "confidence": 0.33,
                "confidence_level": "Low"
            }

    # ======================================================
    # 🔥 NEW: EXPLAIN CASE (VERY IMPORTANT)
    # ======================================================

    def explain_case(self, text):

        if not text:
            return "No case content available."

        try:

            # simple structured explanation (fast + reliable)
            words = text.split()

            short_text = " ".join(words[:120]) if words else text

            explanation = f"""
🔍 Case Summary:
{short_text}...

⚖ Key Insight:
This case revolves around legal interpretation and application of relevant laws.

📌 Likely Outcome Reasoning:
The judgment depends on evidence strength, legal provisions, and judicial interpretation.
"""

            return explanation.strip()

        except Exception as e:

            print("Explain error:", e)

            return "Unable to generate explanation."