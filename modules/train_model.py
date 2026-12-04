import joblib
import os

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

from modules.data_preparation import prepare_training_data
from smart_learning_app import database


# Fetch quiz attempts from the shared SQLite database
conn = database.get_connection()

try:
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            student_id,
            topic,
            percentage,
            attempted_at
        FROM quiz_attempts
        WHERE typeof(student_id) = 'integer'
        ORDER BY attempted_at
    """)

    attempts = [dict(row) for row in cursor.fetchall()]

finally:
    conn.close()


print("Quiz attempts fetched:", len(attempts))


# Prepare training data
df = prepare_training_data(attempts)

print("Training records generated:", len(df))


if len(df) < 20:
    print("Not enough training records to train a reliable model.")
    print("Please collect more genuine quiz attempts.")
    raise SystemExit


# Separate features and target
X = df[
    ["previous_average", "last_score", "score_trend", "attempts"]
]

y = df["next_score"]


# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)


# Train model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)


# Evaluate model
predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)

print("Model Training Complete!")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Mean Absolute Error:", round(mae, 2))


# Save model
os.makedirs("models", exist_ok=True)

joblib.dump(model, "models/performance_model.pkl")

print("Model saved successfully!")