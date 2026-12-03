import json
from modules.data_preparation import prepare_training_data

with open("data/quiz_attempts.json", "r") as file:
    attempts = json.load(file)

training_data = prepare_training_data(attempts)

print("Prepared Training Data:")
print(training_data)

print("\nTotal training records:", len(training_data))