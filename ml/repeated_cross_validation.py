
import numpy as np
import pandas as pd

from sklearn.datasets import make_classification
from sklearn.model_selection import (
    train_test_split,
    RepeatedStratifiedKFold,
    cross_val_score
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)


# ==========================================
# 1. GENERATE SYNTHETIC STUDENT DATA
# ==========================================

X, y = make_classification(
    n_samples=2000,
    n_features=5,
    n_informative=4,
    n_redundant=0,
    n_classes=2,
    weights=[0.88, 0.12],
    class_sep=0.8,
    random_state=42
)

feature_names = [
    "quiz_score",
    "lesson_completion",
    "skill_proficiency",
    "study_hours",
    "attempts"
]

X = pd.DataFrame(X, columns=feature_names)

print("\n========== DATASET INFORMATION ==========")
print("Total records:", len(X))
print("Number of features:", X.shape[1])
print("\nClass distribution:")
print(pd.Series(y).value_counts().sort_index())


# ==========================================
# 2. TRAIN-TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    stratify=y,
    random_state=42
)

print("\n========== DATA SPLIT ==========")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))


# ==========================================
# 3. BUILD MACHINE LEARNING PIPELINE
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42
    ))
])


# ==========================================
# 4. REPEATED STRATIFIED CROSS-VALIDATION
# ==========================================

cv = RepeatedStratifiedKFold(
    n_splits=5,
    n_repeats=5,
    random_state=42
)

scoring_metrics = [
    "accuracy",
    "precision",
    "recall",
    "f1"
]

results = {}

print("\n========== REPEATED CROSS-VALIDATION ==========")

for metric in scoring_metrics:

    scores = cross_val_score(
        model,
        X_train,
        y_train,
        cv=cv,
        scoring=metric,
        n_jobs=-1
    )

    results[metric] = scores

    print(f"\nMetric: {metric.upper()}")
    print("Number of evaluations:", len(scores))
    print(f"Mean score: {scores.mean():.4f}")
    print(f"Standard deviation: {scores.std():.4f}")
    print(f"Minimum score: {scores.min():.4f}")
    print(f"Maximum score: {scores.max():.4f}")


# ==========================================
# 5. FINAL MODEL EVALUATION
# ==========================================

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print("\n========== FINAL TEST RESULTS ==========")

print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
print(f"Precision: {precision_score(y_test, y_pred, zero_division=0):.4f}")
print(f"Recall:    {recall_score(y_test, y_pred, zero_division=0):.4f}")
print(f"F1 Score:  {f1_score(y_test, y_pred, zero_division=0):.4f}")


# ==========================================
# 6. SAVE CROSS-VALIDATION REPORT
# ==========================================

report_data = []

for metric, scores in results.items():

    for evaluation_number, score in enumerate(scores, start=1):

        report_data.append({
            "metric": metric,
            "evaluation": evaluation_number,
            "score": score
        })

report = pd.DataFrame(report_data)

report.to_csv(
    "repeated_cross_validation_report.csv",
    index=False
)

print("\nReport saved: repeated_cross_validation_report.csv")


# ==========================================
# 7. SAVE SUMMARY REPORT
# ==========================================

summary = pd.DataFrame([
    {
        "metric": metric,
        "mean_score": scores.mean(),
        "standard_deviation": scores.std(),
        "minimum_score": scores.min(),
        "maximum_score": scores.max()
    }
    for metric, scores in results.items()
])

summary.to_csv(
    "repeated_cross_validation_summary.csv",
    index=False
)

print("Summary saved: repeated_cross_validation_summary.csv")

print("\nRepeated cross-validation completed successfully.")
