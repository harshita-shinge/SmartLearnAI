import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import joblib
import os


# DEMO DATA ONLY — replace with actual student records later
data = {
    "previous_average": [
        45, 50, 60, 70, 80, 90, 35, 55, 65, 75,
        85, 40, 48, 58, 68, 78, 88, 30, 52, 62
    ],
    "last_score": [
        50, 55, 65, 72, 85, 92, 40, 60, 70, 80,
        90, 45, 52, 62, 70, 82, 95, 35, 57, 67
    ],
    "score_trend": [
        5, 5, 5, 2, 5, 2, 5, 5, 5, 5,
        5, 5, 4, 4, 2, 4, 7, 5, 5, 5
    ],
    "attempts": [
        2, 3, 4, 5, 6, 7, 2, 3, 4, 5,
        6, 2, 3, 4, 5, 6, 7, 2, 3, 4
    ],
    "next_score": [
        52, 57, 67, 74, 83, 90, 42, 62, 68, 78,
        88, 47, 54, 64, 72, 80, 93, 37, 59, 69
    ]
}

df = pd.DataFrame(data)

# Input features
X = df[
    ["previous_average", "last_score", "score_trend", "attempts"]
]

# Target: next quiz score
y = df["next_score"]

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train the model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Evaluate the model
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)

print("Model Training Complete!")
print("Mean Absolute Error:", round(mae, 2))

# Save the trained model
os.makedirs("models", exist_ok=True)

joblib.dump(model, "models/performance_model.pkl")

print("Model saved successfully!")