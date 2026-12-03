from modules.ml_engine import analyze_topic_performance, generate_recommendations, get_weak_topics

attempts = [
    {"topic": "Python", "percentage": 90},
    {"topic": "Machine Learning", "percentage": 40},
    {"topic": "Statistics", "percentage": 60},
    {"topic": "Python", "percentage": 80},
    {"topic": "Machine Learning", "percentage": 50}
]

result = analyze_topic_performance(attempts)

print(result)

weak_topics = get_weak_topics(result)

print("Weak Topics:", weak_topics)

recommendations = generate_recommendations(weak_topics)

print("Recommendations:", recommendations)