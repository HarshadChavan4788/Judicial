# analytics/trend_analysis.py

import sqlite3
import pandas as pd

DATABASE_PATH = "database/judicial.db"


class TrendAnalysis:

    def __init__(self):
        try:
            self.conn = sqlite3.connect(DATABASE_PATH)
        except Exception as e:
            print("Database connection error:", e)
            self.conn = None

    # ---------------------------------
    # Year-wise Case Count
    # ---------------------------------
    def year_wise_case_count(self):

        query = """
        SELECT year, COUNT(*) as total
        FROM cases
        GROUP BY year
        ORDER BY year
        """

        try:
            if self.conn:
                return pd.read_sql_query(query, self.conn)
        except Exception as e:
            print("Year trend error:", e)

        return pd.DataFrame(columns=["year", "total"])

    # ---------------------------------
    # Month-wise Case Count
    # ---------------------------------
    def month_wise_case_count(self):

        query = """
        SELECT 
            strftime('%Y-%m', judgment_date) as year_month,
            COUNT(*) as total
        FROM cases
        WHERE judgment_date IS NOT NULL
        GROUP BY year_month
        ORDER BY year_month
        """

        try:
            if self.conn:
                return pd.read_sql_query(query, self.conn)
        except Exception as e:
            print("Month trend error:", e)

        return pd.DataFrame(columns=["year_month", "total"])

    # ---------------------------------
    # Outcome Distribution
    # ---------------------------------
    def outcome_distribution(self):

        query = """
        SELECT year, outcome, COUNT(*) as total
        FROM cases
        WHERE outcome IS NOT NULL
        GROUP BY year, outcome
        """

        try:
            if self.conn:
                return pd.read_sql_query(query, self.conn)
        except Exception as e:
            print("Outcome distribution error:", e)

        return pd.DataFrame(columns=["year", "outcome", "total"])

    # ---------------------------------
    # Cluster Distribution
    # ---------------------------------
    def cluster_distribution(self):

        query = """
        SELECT cluster_id, COUNT(*) as total
        FROM cases
        GROUP BY cluster_id
        ORDER BY total DESC
        """

        try:
            if self.conn:
                return pd.read_sql_query(query, self.conn)
        except Exception as e:
            print("Cluster distribution error:", e)

        return pd.DataFrame(columns=["cluster_id", "total"])

    # ---------------------------------
    # Close DB Connection
    # ---------------------------------
    def close(self):

        try:
            if self.conn:
                self.conn.close()
        except Exception as e:
            print("DB close error:", e)