# ml/time_to_disposal_model.py

import sqlite3
import pandas as pd
import numpy as np
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score


DATABASE_PATH = "database/judicial.db"
MODEL_PATH = "models/time_predictor.pkl"


class TimeToDisposalModel:

    def __init__(self):

        try:
            self.conn = sqlite3.connect(DATABASE_PATH)
        except Exception as e:
            raise Exception(f"Database connection failed: {e}")

    # -------------------------------------------------------
    # CHECK COLUMN EXISTS
    # -------------------------------------------------------

    def column_exists(self, table, column):

        cursor = self.conn.cursor()

        cursor.execute(f"PRAGMA table_info({table})")

        columns = [row[1] for row in cursor.fetchall()]

        return column in columns

    # -------------------------------------------------------
    # LOAD DATA
    # -------------------------------------------------------

    def load_data(self):

        if not self.column_exists("cases", "cluster_id"):

            raise Exception(
                "cluster_id column missing in cases table. "
                "Run clustering first."
            )

        query = """
        SELECT cluster_id, year, outcome, disposal_time
        FROM cases
        WHERE disposal_time IS NOT NULL
        """

        df = pd.read_sql_query(query, self.conn)

        if df.empty:
            raise Exception("No disposal_time data found.")

        # Clean dataset
        df = df.dropna()

        # Convert outcome to numeric safely
        df["outcome_encoded"] = (
            df["outcome"]
            .astype("category")
            .cat.codes
        )

        df = df.drop(columns=["outcome"])

        print("📦 Training samples:", len(df))

        return df

    # -------------------------------------------------------
    # TRAIN MODEL
    # -------------------------------------------------------

    def train(self):

        df = self.load_data()

        X = df[["cluster_id", "year", "outcome_encoded"]]
        y = df["disposal_time"]

        if len(df) < 20:
            raise Exception("Dataset too small for training.")

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            random_state=42
        )

        model = RandomForestRegressor(
            n_estimators=200,
            random_state=42
        )

        print("🔬 Training time-to-disposal model...")

        model.fit(X_train, y_train)

        preds = model.predict(X_test)

        print("\n📊 Model Evaluation")

        print("MAE:", mean_absolute_error(y_test, preds))
        print("R2 Score:", r2_score(y_test, preds))

        os.makedirs("models", exist_ok=True)

        joblib.dump(model, MODEL_PATH)

        print("✅ Model saved to:", MODEL_PATH)

    # -------------------------------------------------------
    # CLOSE DB CONNECTION
    # -------------------------------------------------------

    def close(self):

        if self.conn:
            self.conn.close()


# -------------------------------------------------------
# TRAIN MODEL
# -------------------------------------------------------

if __name__ == "__main__":

    model = TimeToDisposalModel()
    model.train()
    model.close()