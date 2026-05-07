# analytics/dashboard_stats.py

from services.db_service import DBService


def get_dashboard_stats():
    """
    Fetch dashboard statistics from database (SAFE VERSION)
    """

    db = DBService()

    try:
        # -----------------------------
        # Total cases
        # -----------------------------
        total_row = db.fetch_one(
            "SELECT COUNT(*) as count FROM cases"
        )

        # -----------------------------
        # Allowed cases
        # -----------------------------
        allowed_row = db.fetch_one(
            "SELECT COUNT(*) as count FROM cases WHERE outcome='Allowed'"
        )

        # -----------------------------
        # Dismissed cases
        # -----------------------------
        dismissed_row = db.fetch_one(
            "SELECT COUNT(*) as count FROM cases WHERE outcome='Dismissed'"
        )

        stats = {
            "total": total_row["count"] if total_row else 0,
            "allowed": allowed_row["count"] if allowed_row else 0,
            "dismissed": dismissed_row["count"] if dismissed_row else 0
        }

        return stats

    except Exception as e:
        print("Dashboard stats error:", e)
        return {
            "total": 0,
            "allowed": 0,
            "dismissed": 0
        }

    finally:
        db.close()