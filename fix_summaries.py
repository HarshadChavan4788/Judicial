from services.db_service import DBService

db = DBService()

db.execute("""
UPDATE cases
SET ai_summary = NULL
WHERE ai_summary LIKE 'AI error:%'
   OR ai_summary LIKE 'Skipped%'
   OR ai_summary LIKE '%quota%'
   OR ai_summary LIKE '%RESOURCE_EXHAUSTED%'
""")

print("✅ Cleaned bad summaries")