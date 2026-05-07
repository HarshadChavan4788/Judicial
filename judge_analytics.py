import sqlite3
import pandas as pd
import math
import re

DATABASE_PATH = "database/judicial.db"


class JudgeAnalytics:

    def __init__(self):

        try:
            self.conn = sqlite3.connect(DATABASE_PATH)
        except Exception as e:
            raise Exception(f"Database connection failed: {e}")

    # ======================================================
    # LOAD DATA
    # ======================================================

    def load_data(self):

        query = """
        SELECT judges, outcome, cluster_id
        FROM cases
        WHERE judges IS NOT NULL
        """

        try:
            df = pd.read_sql_query(query, self.conn)
        except Exception as e:
            print("Database query failed:", e)
            return pd.DataFrame()

        return df

    # ======================================================
    # CLEAN JUDGE NAMES 🔥
    # ======================================================

    def clean_judge_name(self, name):

        name = name.upper()

        # remove unwanted words
        name = re.sub(r"HON'?BLE", "", name)
        name = re.sub(r"JUSTICE", "", name)

        name = name.replace(".", "")
        name = name.strip()

        return name

    # ======================================================
    # EXPLODE MULTIPLE JUDGES
    # ======================================================

    def explode_judges(self, df):

        if df.empty:
            return df

        df["judges"] = df["judges"].fillna("").astype(str)

        df["judges"] = df["judges"].str.split(",")

        df = df.explode("judges")

        df["judges"] = df["judges"].str.strip()

        # 🔥 CLEAN NAMES
        df["judges"] = df["judges"].apply(self.clean_judge_name)

        df = df[df["judges"] != ""]

        return df

    # ======================================================
    # MAP CLUSTER → SPECIALIZATION 🔥
    # ======================================================

    def get_specialization(self, cluster_id):

        mapping = {
            0: "General",
            1: "Criminal Law",
            2: "Civil Law",
            3: "Constitutional",
            4: "Corporate",
            5: "Tax",
        }

        return mapping.get(cluster_id, "General")

    # ======================================================
    # COMPUTE RANKED STATISTICS
    # ======================================================

    def compute_ranked_statistics(self):

        df = self.load_data()

        if df.empty:
            return []

        df = self.explode_judges(df)

        judge_group = df.groupby("judges")

        judge_stats = []

        for judge, group in judge_group:

            total_cases = len(group)

            # 🔥 Ignore low data judges
            if total_cases < 5:
                continue

            allowed = len(group[group["outcome"] == "Allowed"])
            dismissed = len(group[group["outcome"] == "Dismissed"])
            partial = len(group[group["outcome"] == "Partially Allowed"])

            allow_rate = (allowed / total_cases) * 100 if total_cases else 0
            dismiss_rate = (dismissed / total_cases) * 100 if total_cases else 0

            # 🔥 Specialization
            if "cluster_id" in group.columns:
                top_cluster = group["cluster_id"].mode()
                cluster_id = int(top_cluster.iloc[0]) if not top_cluster.empty else 0
            else:
                cluster_id = 0

            specialization = self.get_specialization(cluster_id)

            # 🔥 BETTER RANKING FORMULA
            weighted_score = (
                (allow_rate * 0.6) +
                ((total_cases / 50) * 40)
            )

            judge_stats.append({
                "name": judge.title(),
                "total": total_cases,
                "allowed": allowed,
                "dismissed": dismissed,
                "partial": partial,
                "allowed_rate": round(allow_rate, 2),
                "dismissed_rate": round(dismiss_rate, 2),
                "cluster": specialization,
                "score": weighted_score
            })

        # 🔥 SORT BY SCORE
        judge_stats = sorted(
            judge_stats,
            key=lambda x: x["score"],
            reverse=True
        )

        return judge_stats

    # ======================================================
    # CLOSE CONNECTION
    # ======================================================

    def close(self):

        if self.conn:
            self.conn.close()