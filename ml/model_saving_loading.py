
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score


# ==========================================
# 1. GENERATE SAMPLE EDU MIND DATA
# ==========================================

np.random.seed(42)

size = 1500

data = pd.DataFrame({
    "quiz_score": np.random.uniform(20, 100, size),
    "lesson_completion": np.random.uniform(10, 100, size),
    "skill_proficiency": np.random.uniform(10, 100, size),
    "study_hours": np.random.uniform(1, 12, size),
    "attempts": np.random.randint(1, 8, size)
})

risk_score = (
    (100 - data["quiz_score"]) * 0.35
    + (100 - data["lesson_completion"]) * 0.25
    + (100 - data["skill_proficiency"]) * 0.25
    - data["study_hours"] * 1.5
    + data["attempts"]
)

probability = 1 / (
    1 + np.exp(-(risk_score - 38) / 12)
)

data["needs_practice"] = np.random.binomial(
    1,
    probability
)


# ==========================================
# 2. PREPARE TRAINING DATA
# ==========================================

features = [
    "quiz_score",
    "lesson_completion",
    "skill_proficiency",
    "study_hours",
    "attempts"
]

X = data[features]
y = data["needs_practice"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# ==========================================
# 3. BUILD AND TRAIN PIPELINE
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

model.fit(X_train, y_train)

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)
f1 = f1_score(y_test, predictions, zero_division=0)

print("\n========== TRAINED MODEL RESULTS ==========")
print(f"Accuracy: {accuracy:.4f}")
print(f"F1 Score: {f1:.4f}")


# ==========================================
# 4. SAVE COMPLETE PIPELINE
# ==========================================

model_path = "edumind_student_practice_model.joblib"

joblib.dump(model, model_path)

print("\nModel saved successfully:")
print(model_path)


# ==========================================
# 5. LOAD SAVED MODEL
# ==========================================

loaded_model = joblib.load(model_path)

print("\nModel loaded successfully.")

print("Loaded pipeline steps:")
print(loaded_model.named_steps.keys())


# ==========================================
# 6. VERIFY LOADED MODEL
# ==========================================

original_predictions = model.predict(X_test)
loaded_predictions = loaded_model.predict(X_test)

predictions_match = np.array_equal(
    original_predictions,
    loaded_predictions
)

print("\n========== MODEL VERIFICATION ==========")
print("Original and loaded predictions match:", predictions_match)

if not predictions_match:
    raise RuntimeError("Loaded model predictions do not match!")


# ==========================================
# 7. PREDICT A NEW STUDENT
# ==========================================

new_student = pd.DataFrame([{
    "quiz_score": 42,
    "lesson_completion": 45,
    "skill_proficiency": 40,
    "study_hours": 2.5,
    "attempts": 5
}])

prediction = loaded_model.predict(new_student)[0]

probabilities = loaded_model.predict_proba(new_student)[0]

practice_probability = probabilities[
    list(loaded_model.classes_).index(1)
]

print("\n========== NEW STUDENT PREDICTION ==========")

print("Quiz score:", new_student.iloc[0]["quiz_score"])
print("Lesson completion:", new_student.iloc[0]["lesson_completion"])
print("Skill proficiency:", new_student.iloc[0]["skill_proficiency"])
print("Study hours:", new_student.iloc[0]["study_hours"])
print("Attempts:", new_student.iloc[0]["attempts"])

print(
    "Prediction:",
    "Needs Practice" if prediction == 1 else "No Practice Flag"
)

print(f"Needs-practice probability: {practice_probability:.2%}")


# ==========================================
# 8. SAVE PREDICTION REPORT
# ==========================================

report = new_student.copy()

report["prediction"] = prediction
report["needs_practice_probability"] = practice_probability

report.to_csv(
    "model_saving_loading_prediction.csv",
    index=False
)

print("\nPrediction report saved:")
print("model_saving_loading_prediction.csv")

print("\nModel saving and loading completed successfully.")
