

import pandas as pd

from sklearn.model_selection import train_test_split

# Sample EduMind student dataset
data = {
    "quiz_score": [90, 45, 75, 30, 85, 50, 95, 40],
    "attempts": [1, 4, 2, 5, 1, 3, 1, 4],
    "lesson_completion": [100, 40, 80, 30, 95, 50, 100, 45],
    "skill_proficiency": [92, 42, 78, 25, 88, 50, 96, 38],
    "needs_practice": [0, 1, 0, 1, 0, 0, 0, 1]
}

df = pd.DataFrame(data)

# Features
X = df[
    [
        "quiz_score",
        "attempts",
        "lesson_completion",
        "skill_proficiency"
    ]
]

# Target
y = df["needs_practice"]

# Split into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

print("========== TRAINING DATA ==========")
print(X_train)

print("\n========== TESTING DATA ==========")
print(X_test)

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

print("\nTraining target distribution:")
print(y_train.value_counts())

print("\nTesting target distribution:")
print(y_test.value_counts())
