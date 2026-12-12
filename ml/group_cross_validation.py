
import numpy as np
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    GroupKFold,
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
# 1. GENERATE STUDENT-LEVEL LEARNING DATA
# ==========================================

np.random.seed(42)

number_of_students = 400
records_per_student = 5

student_ids = np.repeat(
    np.arange(number_of_students),
    records_per_student
)

total_records = len(student_ids)

student_ability = np.repeat(
    np.random.normal(0, 1, number_of_students),
    records_per_student
)

quiz_score = np.clip(
    65 + student_ability * 12 + np.random.normal(0, 12, total_records),
    0,
    100
)

lesson_completion = np.clip(
    70 + student_ability * 10 + np.random.normal(0, 15, total_records),
    0,
    100
)

study_hours = np.clip(
    5 + student_ability * 1.5 + np.random.normal(0, 2, total_records),
    0,
    15
)

skill_proficiency = np.clip(
    60 + student_ability * 12 + np.random.normal(0, 10, total_records),
    0,
    100
)

attempts = np.random.randint(1, 8, total_records)

# Generate a learning-risk target.
risk_score = (
    (100 - quiz_score) * 0.35
    + (100 - lesson_completion) * 0.25
    + (100 - skill_proficiency) * 0.25
    - study_hours * 1.5
    + attempts * 1.0
)

probability = 1 / (1 + np.exp(-(risk_score - 38) / 12))

needs_practice = np.random.binomial(1, probability)

X = pd.DataFrame({
    "quiz_score": quiz_score,
    "lesson_completion": lesson_completion,
    "study_hours": study_hours,
    "skill_proficiency": skill_proficiency,
    "attempts": attempts
})

y = pd.Series(needs_practice)

groups = student_ids


# ==========================================
# 2. DATASET INFORMATION
# ==========================================

print("\n========== DATASET INFORMATION ==========")

print("Total students:", number_of_students)
print("Total learning records:", total_records)
print("Records per student:", records_per_student)
print("Number of features:", X.shape[1])

print("\nClass distribution:")
print(y.value_counts().sort_index())

print("\nUnique student groups:", len(np.unique(groups)))


# ==========================================
# 3. BUILD MODEL PIPELINE
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000
    ))
])


# ==========================================
# 4. GROUP K-FOLD CROSS-VALIDATION
# ==========================================

group_cv = GroupKFold(n_splits=5)

print("\n========== GROUP K-FOLD VALIDATION ==========")

group_scores = cross_val_score(
    model,
    X,
    y,
    groups=groups,
    cv=group_cv,
    scoring="f1",
    n_jobs=-1
)

for fold, score in enumerate(group_scores, start=1):
    print(f"Fold {fold} F1 Score: {score:.4f}")

print(f"\nMean Group CV F1: {group_scores.mean():.4f}")
print(f"Standard Deviation: {group_scores.std():.4f}")


# ==========================================
# 5. VERIFY STUDENT GROUP SEPARATION
# ==========================================

print("\n========== GROUP SEPARATION CHECK ==========")

for fold, (train_index, validation_index) in enumerate(
    group_cv.split(X, y, groups),
    start=1
):

    train_groups = set(groups[train_index])
    validation_groups = set(groups[validation_index])

    overlap = train_groups.intersection(validation_groups)

    print(f"\nFold {fold}")
    print("Training students:", len(train_groups))
    print("Validation students:", len(validation_groups))
    print("Overlapping students:", len(overlap))


# ==========================================
# 6. FINAL STUDENT-LEVEL HOLDOUT TEST
# ==========================================

unique_students = np.unique(groups)

train_students, test_students = train_test_split(
    unique_students,
    test_size=0.20,
    random_state=42
)

train_mask = np.isin(groups, train_students)
test_mask = np.isin(groups, test_students)

X_train = X.loc[train_mask]
X_test = X.loc[test_mask]

y_train = y.loc[train_mask]
y_test = y.loc[test_mask]

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

print("\n========== STUDENT-LEVEL TEST RESULTS ==========")

print("Training students:", len(train_students))
print("Testing students:", len(test_students))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
print(
    f"Precision: "
    f"{precision_score(y_test, y_pred, zero_division=0):.4f}"
)
print(
    f"Recall:    "
    f"{recall_score(y_test, y_pred, zero_division=0):.4f}"
)
print(
    f"F1 Score:  "
    f"{f1_score(y_test, y_pred, zero_division=0):.4f}"
)


# ==========================================
# 7. SAVE CROSS-VALIDATION REPORT
# ==========================================

report = pd.DataFrame({
    "fold": np.arange(1, len(group_scores) + 1),
    "f1_score": group_scores
})

report.to_csv(
    "group_cross_validation_report.csv",
    index=False
)

summary = pd.DataFrame([{
    "mean_f1": group_scores.mean(),
    "std_f1": group_scores.std(),
    "minimum_f1": group_scores.min(),
    "maximum_f1": group_scores.max(),
    "number_of_folds": len(group_scores)
}])

summary.to_csv(
    "group_cross_validation_summary.csv",
    index=False
)

print("\nReport saved: group_cross_validation_report.csv")
print("Summary saved: group_cross_validation_summary.csv")

print("\nGroup-based cross-validation completed successfully.")
