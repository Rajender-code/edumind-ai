
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# ==========================================
# EduMind AI - Student Practice Prediction
# ==========================================

data = {
    "quiz_score": [90, 45, 75, 30, 85, 50, 95, 40],
    "attempts": [1, 4, 2, 5, 1, 3, 1, 4],
    "lesson_completion": [100, 40, 80, 30, 95, 50, 100, 45],
    "skill_proficiency": [92, 42, 78, 25, 88, 50, 96, 38],
    "needs_practice": [0, 1, 0, 1, 0, 0, 0, 1]
}

df = pd.DataFrame(data)

X = df[
    [
        "quiz_score",
        "attempts",
        "lesson_completion",
        "skill_proficiency"
    ]
]

y = df["needs_practice"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# Create model
model = LogisticRegression(max_iter=1000)

# Train model
model.fit(X_train, y_train)

# Predict test data
y_pred = model.predict(X_test)

# Evaluate model
accuracy = accuracy_score(y_test, y_pred)

print("\n========== MODEL RESULTS ==========")
print("Actual values:", list(y_test))
print("Predicted values:", list(y_pred))
print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# Predict a new student
new_student = pd.DataFrame([{
    "quiz_score": 42,
    "attempts": 4,
    "lesson_completion": 35,
    "skill_proficiency": 38
}])

prediction = model.predict(new_student)

print("\n========== NEW STUDENT PREDICTION ==========")

if prediction[0] == 1:
    print("Student needs additional practice.")
else:
    print("Student does not currently need additional practice.")
