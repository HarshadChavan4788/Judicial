from ml.clustering_engine import ClusteringEngine


if __name__ == "__main__":

    engine = ClusteringEngine(n_clusters=8)

    engine.perform_clustering()