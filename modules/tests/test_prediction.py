from modules.ml_engine import predict_next_score

prediction = predict_next_score(
    previous_average=75,
    last_score=80,
    score_trend=5,
    attempts=4
)

print("Predicted Next Quiz Score:", prediction)