import sqlite3
import os

DATABASE_PATH = "database/judicial.db"


class DBService:

    def __init__(self):

        if not os.path.exists(DATABASE_PATH):
            raise Exception(f"❌ Database not found: {DATABASE_PATH}")

        try:
            self.conn = sqlite3.connect(DATABASE_PATH)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()

        except Exception as e:
            raise Exception(f"❌ DB connection failed: {e}")

    # =====================================================
    # FETCH ONE
    # =====================================================
    def fetch_one(self, query, params=None):

        try:
            self.cursor.execute(query, params or ())
            row = self.cursor.fetchone()
            return dict(row) if row else None

        except Exception as e:
            print("❌ fetch_one error:", e)
            return None

    # =====================================================
    # FETCH ALL
    # =====================================================
    def fetch_all(self, query, params=None):

        try:
            self.cursor.execute(query, params or ())
            rows = self.cursor.fetchall()
            return [dict(r) for r in rows]

        except Exception as e:
            print("❌ fetch_all error:", e)
            return []

    # =====================================================
    # EXECUTE
    # =====================================================
    def execute(self, query, params=None):

        try:
            self.cursor.execute(query, params or ())
            self.conn.commit()
            return True

        except Exception as e:
            print("❌ execute error:", e)
            return False

    # =====================================================
    # EXECUTE MANY
    # =====================================================
    def execute_many(self, query, data):

        try:
            self.cursor.executemany(query, data)
            self.conn.commit()
            return True

        except Exception as e:
            print("❌ execute_many error:", e)
            return False

    # =====================================================
    # 🔥 GET CASE BY ID
    # =====================================================
    def get_case_by_id(self, case_id):

        return self.fetch_one(
            "SELECT * FROM cases WHERE id = ?",
            (case_id,)
        )

    # =====================================================
    # 🔥 SEARCH CASES (fallback)
    # =====================================================
    def search_cases(self, query_text):

        try:
            return self.fetch_all("""
                SELECT *
                FROM cases
                WHERE full_text LIKE ?
                LIMIT 50
            """, (f"%{query_text}%",))
        except Exception as e:
            print("❌ search_cases error:", e)
            return []

    # =====================================================
    # 🔥 BOOKMARKS (FIXED + SAFE)
    # =====================================================
    def add_bookmark(self, case_id):

        try:
            exists = self.fetch_one(
                "SELECT id FROM bookmarks WHERE case_id = ?",
                (case_id,)
            )

            if exists:
                return False

            return self.execute(
                "INSERT INTO bookmarks (case_id) VALUES (?)",
                (case_id,)
            )

        except Exception as e:
            print("❌ add_bookmark error:", e)
            return False

    def remove_bookmark(self, case_id):

        try:
            return self.execute(
                "DELETE FROM bookmarks WHERE case_id = ?",
                (case_id,)
            )
        except Exception as e:
            print("❌ remove_bookmark error:", e)
            return False

    def get_bookmarks(self):

        try:
            return self.fetch_all("""
                SELECT 
                    c.id AS case_id,
                    c.case_number,
                    c.petitioner,
                    c.respondent,
                    c.summary,
                    c.pdf_path,
                    c.year,
                    c.outcome,
                    c.judges,
                    c.court,
                    b.created_at
                FROM bookmarks b
                JOIN cases c ON b.case_id = c.id
                ORDER BY b.created_at DESC
            """)
        except Exception as e:
            print("❌ get_bookmarks error:", e)
            return []

    # =====================================================
    # 🔥 DASHBOARD STATS
    # =====================================================
    def get_stats(self):

        try:
            total = self.fetch_one("SELECT COUNT(*) as count FROM cases")
            allowed = self.fetch_one("""
                SELECT COUNT(*) as count FROM cases
                WHERE outcome = 'Allowed'
            """)
            dismissed = self.fetch_one("""
                SELECT COUNT(*) as count FROM cases
                WHERE outcome = 'Dismissed'
            """)
            partial = self.fetch_one("""
                SELECT COUNT(*) as count FROM cases
                WHERE outcome = 'Partially Allowed'
            """)

            return {
                "total": total["count"] if total else 0,
                "allowed": allowed["count"] if allowed else 0,
                "dismissed": dismissed["count"] if dismissed else 0,
                "partial": partial["count"] if partial else 0
            }

        except Exception as e:
            print("❌ get_stats error:", e)
            return {"total": 0, "allowed": 0, "dismissed": 0, "partial": 0}

    # =====================================================
    # 🔥 FILTER CASES
    # =====================================================
    def get_cases_filtered(self, year=None, outcome=None, court=None):

        try:
            query = "SELECT * FROM cases WHERE 1=1"
            params = []

            if year:
                query += " AND year = ?"
                params.append(year)

            if outcome:
                query += " AND outcome = ?"
                params.append(outcome)

            if court:
                query += " AND court = ?"
                params.append(court)

            return self.fetch_all(query, tuple(params))

        except Exception as e:
            print("❌ filter error:", e)
            return []

    # =====================================================
    # 🔥 JUDGE ANALYTICS DATA
    # =====================================================
    def get_judge_data(self):

        try:
            return self.fetch_all("""
                SELECT judges, outcome, cluster_id
                FROM cases
                WHERE judges IS NOT NULL
                AND judges != 'Unknown'
            """)
        except Exception as e:
            print("❌ get_judge_data error:", e)
            return []

    # =====================================================
    # 🔥 CITATION METRICS
    # =====================================================
    def get_citation_metrics(self):

        try:
            return self.fetch_all("""
                SELECT citation, in_degree, pagerank
                FROM citation_metrics
                ORDER BY in_degree DESC
                LIMIT 20
            """)
        except Exception as e:
            print("❌ citation error:", e)
            return []

    # =====================================================
    # 🔥 DB HEALTH CHECK
    # =====================================================
    def check_connection(self):

        try:
            self.cursor.execute("SELECT 1")
            return True
        except Exception as e:
            print("❌ DB health check failed:", e)
            return False

    # =====================================================
    # CLOSE CONNECTION
    # =====================================================
    def close(self):

        try:
            if self.conn:
                self.conn.close()
        except Exception as e:
            print("❌ close error:", e)