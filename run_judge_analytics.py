from analytics.judge_analytics import JudgeAnalytics


if __name__ == "__main__":

    analytics = JudgeAnalytics()

    stats = analytics.compute_ranked_statistics()

    for rank, judge in enumerate(stats[:10], start=1):

        print(f"\nRank #{rank}")
        print("Judge:", judge["name"])
        print("Total Cases:", judge["total"])
        print("Allowed:", judge["allowed"])
        print("Dismissed:", judge["dismissed"])
        print("Allowed Rate:", judge["allowed_rate"], "%")
        print("Top Cluster:", judge["cluster"])

    analytics.close()