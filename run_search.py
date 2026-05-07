from nlp.embedding_engine import EmbeddingEngine
from database.db_manager import DatabaseManager


if __name__ == "__main__":

    engine = EmbeddingEngine()
    db = DatabaseManager()

    query = input("Enter legal query: ")

    results = engine.search(query, top_k=5)

    print("\n🔎 Raw Results:\n", results)

    print("\n🔎 Top Similar Cases:\n")

    for result in results:

        case_id = result["case_id"]

        print("Searching for ID:", case_id)

        db.cursor.execute(
            "SELECT case_number, outcome FROM cases WHERE id = ?",
            (int(case_id),)
        )

        row = db.cursor.fetchone()

        if row:

            print(
                f"{row[0]} | Outcome: {row[1]} | Score: {result['final_score']:.3f}"
            )

        else:

            print("⚠ Case not found in DB!")

        print("-" * 40)

    db.close()