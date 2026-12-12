
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# ==========================================
# 1. Generate simulated student data
# ==========================================

np.random.seed(42)

number_of_students = 1000

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, number_of_students),
    "attempts": np.random.randint(1, 7, number_of_students),
    "lesson_completion": np.random.randint(20, 101, number_of_students),
    "skill_proficiency": np.random.randint(20, 101, number_of_students)
})

# Simulated learning-risk score
risk_score = (
    0.45 * (100 - df["quiz_score"]) / 100
    + 0.25 * (100 - df["lesson_completion"]) / 100
    + 0.20 * (100 - df["skill_proficiency"]) / 100
    + 0.10 * (df["attempts"] - 1) / 5
)

# Convert risk into a probability
probability = 1 / (1 + np.exp(-10 * (risk_score - 0.45)))

# Simulate an outcome with some uncertainty
df["needs_practice"] = (
    np.random.random(number_of_students) < probability
).astype(int)

print("Total students:", len(df))
print("\nTarget distribution:")
print(df["needs_practice"].value_counts())

# ==========================================
# 2. Select features and target
# ==========================================

X = df[
    [
        "quiz_score",
        "attempts",
        "lesson_completion",
        "skill_proficiency"
    ]
]

y = df["needs_practice"]

# ==========================================
# 3. Split training and testing data
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# ==========================================
# 4. Build ML pipeline
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000))
])

# ==========================================
# 5. Train model
# ==========================================

model.fit(X_train, y_train)

# ==========================================
# 6. Evaluate model
# ==========================================

predictions = model.predict(X_test)

print("\n========== MODEL EVALUATION ==========")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print(
    "Accuracy:",
    round(accuracy_score(y_test, predictions) * 100, 2),
    "%"
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

print("\nClassification Report:")
print(classification_report(y_test, predictions))

# ==========================================
# 7. Cross-validation
# ==========================================

scores = cross_val_score(
    model,
    X_train,
    y_train,
    cv=5,
    scoring="accuracy"
)

print("\n========== CROSS VALIDATION ==========")
print("Fold accuracies:", scores)
print("Average CV accuracy:", round(scores.mean() * 100, 2), "%")

# ==========================================
# 8. Predict a new student
# ==========================================

new_student = pd.DataFrame([{
    "quiz_score": 42,
    "attempts": 4,
    "lesson_completion": 35,
    "skill_proficiency": 38
}])

prediction = model.predict(new_student)[0]
probabilities = model.predict_proba(new_student)[0]

print("\n========== NEW STUDENT PREDICTION ==========")

print("Needs practice:", "Yes" if prediction == 1 else "No")
print("Probability of needing practice:", round(probabilities[1] * 100, 2), "%")




# ==========================================
# 9. Understand model coefficients
# ==========================================

classifier = model.named_steps["classifier"]

coefficients = pd.DataFrame({
    "feature": X.columns,
    "coefficient": classifier.coef_[0]
})

coefficients["absolute_importance"] = (
    coefficients["coefficient"].abs()
)

coefficients = coefficients.sort_values(
    by="absolute_importance",
    ascending=False
)

print("\n========== FEATURE ANALYSIS ==========")
print(coefficients.to_string(index=False))

print("\n========== INTERPRETATION ==========")

for _, row in coefficients.iterrows():
    direction = (
        "increases"
        if row["coefficient"] > 0
        else "decreases"
    )

    print(
        f"{row['feature']} {direction} "
        "the predicted likelihood of needing practice."
    )
