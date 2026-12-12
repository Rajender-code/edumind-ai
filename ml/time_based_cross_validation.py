
import numpy as np
import pandas as pd

from sklearn.model_selection import (
    TimeSeriesSplit,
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
# 1. GENERATE TIME-ORDERED STUDENT DATA
# ==========================================

np.random.seed(42)

number_of_records = 2000

dates = pd.date_range(
    start="2025-01-01",
    periods=number_of_records,
    freq="D"
)

quiz_score = np.clip(
    np.random.normal(65, 15, number_of_records),
    0,
    100
)

lesson_completion = np.clip(
    np.random.normal(70, 18, number_of_records),
    0,
    100
)

skill_proficiency = np.clip(
    np.random.normal(60, 17, number_of_records),
    0,
    100
)

study_hours = np.clip(
    np.random.normal(5, 2, number_of_records),
    0,
    15
)

attempts = np.random.randint(
    1,
    8,
    number_of_records
)

# Generate a learning-risk probability.
risk_score = (
    (100 - quiz_score) * 0.35
    + (100 - lesson_completion) * 0.25
    + (100 - skill_proficiency) * 0.25
    - study_hours * 1.5
    + attempts
)

probability = 1 / (
    1 + np.exp(-(risk_score - 38) / 12)
)

needs_practice = np.random.binomial(
    1,
    probability
)

df = pd.DataFrame({
    "date": dates,
    "quiz_score": quiz_score,
    "lesson_completion": lesson_completion,
    "skill_proficiency": skill_proficiency,
    "study_hours": study_hours,
    "attempts": attempts,
    "needs_practice": needs_practice
})

df = df.sort_values("date").reset_index(drop=True)


# ==========================================
# 2. DATASET INFORMATION
# ==========================================

print("\n========== DATASET INFORMATION ==========")

print("Total records:", len(df))
print("First date:", df["date"].min().date())
print("Last date:", df["date"].max().date())

print("\nClass distribution:")
print(df["needs_practice"].value_counts().sort_index())


# ==========================================
# 3. FEATURES AND TARGET
# ==========================================

feature_columns = [
    "quiz_score",
    "lesson_completion",
    "skill_proficiency",
    "study_hours",
    "attempts"
]

X = df[feature_columns]
y = df["needs_practice"]


# ==========================================
# 4. BUILD MODEL PIPELINE
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000
    ))
])


# ==========================================
# 5. TIME-BASED CROSS-VALIDATION
# ==========================================

time_cv = TimeSeriesSplit(n_splits=5)

print("\n========== TIME-BASED CROSS-VALIDATION ==========")

fold_results = []

for fold, (train_index, test_index) in enumerate(
    time_cv.split(X),
    start=1
):

    X_train = X.iloc[train_index]
    X_test = X.iloc[test_index]

    y_train = y.iloc[train_index]
    y_test = y.iloc[test_index]

    # Verify chronological ordering.
    train_last_date = df.iloc[train_index]["date"].max()
    test_first_date = df.iloc[test_index]["date"].min()

    assert train_last_date < test_first_date

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test,
        predictions,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        zero_division=0
    )

    fold_results.append({
        "fold": fold,
        "training_records": len(train_index),
        "testing_records": len(test_index),
        "training_end_date": train_last_date.date(),
        "testing_start_date": test_first_date.date(),
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1
    })

    print(f"\nFold {fold}")
    print("Training records:", len(train_index))
    print("Testing records:", len(test_index))
    print("Training ends:", train_last_date.date())
    print("Testing starts:", test_first_date.date())
    print("Chronological order verified: YES")
    print(f"Accuracy:  {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1 Score:  {f1:.4f}")


# ==========================================
# 6. CROSS-VALIDATION SUMMARY
# ==========================================

results_df = pd.DataFrame(fold_results)

print("\n========== TIME-BASED CV SUMMARY ==========")

for metric in ["accuracy", "precision", "recall", "f1"]:

    print(f"\n{metric.upper()}")
    print(f"Mean: {results_df[metric].mean():.4f}")
    print(f"Standard deviation: {results_df[metric].std():.4f}")


# ==========================================
# 7. SAVE REPORTS
# ==========================================

results_df.to_csv(
    "time_based_cross_validation_report.csv",
    index=False
)

summary_df = results_df[
    ["accuracy", "precision", "recall", "f1"]
].agg(["mean", "std", "min", "max"]).T

summary_df.to_csv(
    "time_based_cross_validation_summary.csv"
)

print("\nReport saved: time_based_cross_validation_report.csv")
print("Summary saved: time_based_cross_validation_summary.csv")

print("\nTime-based cross-validation completed successfully.")
