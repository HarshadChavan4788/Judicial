import re
import sqlite3
import networkx as nx
import pandas as pd

DATABASE_PATH = "database/judicial.db"


class CitationNetworkAnalyzer:

    def __init__(self):
        self.conn = sqlite3.connect(DATABASE_PATH)
        self.cursor = self.conn.cursor()
        self.graph = nx.DiGraph()

    # ======================================================
    # 🔥 EXTRACT CITATIONS + STORE RELATIONS
    # ======================================================
    def extract_citations(self):

        self.cursor.execute("DELETE FROM citations")

        self.cursor.execute("""
            SELECT id, full_text
            FROM cases
        """)

        cases = self.cursor.fetchall()

        if not cases:
            print("⚠ No cases found.")
            return

        scc_pattern = r"\(\d{4}\)\s+\d+\s+SCC\s+\d+"
        air_pattern = r"AIR\s+\d{4}\s+SC\s+\d+"

        total_links = 0

        for case_id, text in cases:

            if not text:
                continue

            matches = re.findall(scc_pattern, text)
            matches += re.findall(air_pattern, text)

            for citation in matches:

                citation = citation.strip()

                if citation:

                    # store in DB
                    self.cursor.execute("""
                        INSERT INTO citations (source_case_id, cited_case)
                        VALUES (?, ?)
                    """, (case_id, citation))

                    # build graph
                    self.graph.add_edge(case_id, citation)

                    total_links += 1

        self.conn.commit()

        print(f"✅ Extracted {total_links} citation links")

    # ======================================================
    # 🔥 COMPUTE METRICS
    # ======================================================
    def compute_metrics(self):

        if len(self.graph.nodes) == 0:
            print("⚠ Graph empty")
            return pd.DataFrame()

        try:
            in_degree = dict(self.graph.in_degree())
            pagerank = nx.pagerank(self.graph)

        except Exception as e:
            print("PageRank error:", e)
            return pd.DataFrame()

        results = []

        for node in self.graph.nodes:

            # only citation nodes (strings)
            if isinstance(node, str):

                results.append({
                    "citation": node,
                    "in_degree": in_degree.get(node, 0),
                    "pagerank": pagerank.get(node, 0)
                })

        return pd.DataFrame(results)

    # ======================================================
    # 🔥 SAVE METRICS (FIXED)
    # ======================================================
    def save_to_database(self, df):

        if df.empty:
            print("⚠ No data to save")
            return

        self.cursor.execute("DELETE FROM citation_metrics")

        data = []

        for _, row in df.iterrows():

            citation = row["citation"]
            in_degree = int(row["in_degree"])
            pagerank = float(row["pagerank"])

            data.append((
                citation,
                in_degree,
                pagerank
            ))

        self.cursor.executemany("""
            INSERT INTO citation_metrics
            (citation, in_degree, pagerank)
            VALUES (?, ?, ?)
        """, data)

        self.conn.commit()

        print("✅ Citation metrics saved")

    # ======================================================
    # 🚀 RUN PIPELINE
    # ======================================================
    def run(self):

        print("🚀 Running Citation Analysis...")

        self.extract_citations()

        df = self.compute_metrics()

        if df.empty:
            print("⚠ No citation data extracted")
            return

        print("\n🔥 Top 10 Influential Citations:\n")
        print(df.sort_values("in_degree", ascending=False).head(10))

        self.save_to_database(df)

        self.conn.close()