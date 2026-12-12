
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import (
    train_test_split,
    learning_curve,
    StratifiedKFold
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, make_scorer

# ==========================================
# 1. GENERATE SYNTHETIC STUDENT DATA
# ==========================================

np.random.seed(42)

n = 2000

data = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "skill_proficiency": np.random.randint(20, 101, n),
    "study_hours": np.random.uniform(0, 10, n),
    "attempts": np.random.randint(1, 10, n)
})

risk_score = (
    (100 - data["quiz_score"]) * 0.035
    + (100 - data["lesson_completion"]) * 0.025
    + (100 - data["skill_proficiency"]) * 0.025
    - data["study_hours"] * 0.20
    + data["attempts"] * 0.30
)

probability = 1 / (1 + np.exp(-(risk_score - 7.5)))

data["needs_practice"] = np.random.binomial(
    1, probability
)

features = [
    "quiz_score",
    "lesson_completion",
    "skill_proficiency",
    "study_hours",
    "attempts"
]

X = data[features]
y = data["needs_practice"]

# ==========================================
# 2. TRAIN / TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# ==========================================
# 3. BUILD MODEL PIPELINE
# ==========================================

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

# ==========================================
# 4. LEARNING CURVE ANALYSIS
# ==========================================

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scorer = make_scorer(
    f1_score,
    zero_division=0
)

train_sizes, train_scores, validation_scores = learning_curve(
    model,
    X_train,
    y_train,
    train_sizes=np.linspace(0.1, 1.0, 8),
    cv=cv,
    scoring=scorer,
    n_jobs=-1
)

# ==========================================
# 5. CALCULATE MEAN AND STANDARD DEVIATION
# ==========================================

train_mean = np.mean(train_scores, axis=1)
train_std = np.std(train_scores, axis=1)

validation_mean = np.mean(validation_scores, axis=1)
validation_std = np.std(validation_scores, axis=1)

print("\n========== LEARNING CURVE RESULTS ==========")

for i in range(len(train_sizes)):

    print(f"\nTraining samples: {train_sizes[i]}")

    print(
        "Training F1:",
        round(train_mean[i], 4)
    )

    print(
        "Validation F1:",
        round(validation_mean[i], 4)
    )

# ==========================================
# 6. FINAL TEST PERFORMANCE
# ==========================================

model.fit(X_train, y_train)

test_predictions = model.predict(X_test)

test_f1 = f1_score(
    y_test,
    test_predictions,
    zero_division=0
)

print("\nFinal Test F1 Score:", round(test_f1, 4))

# ==========================================
# 7. SAVE LEARNING CURVE GRAPH
# ==========================================

plt.figure(figsize=(10, 6))

plt.plot(
    train_sizes,
    train_mean,
    marker="o",
    label="Training F1"
)

plt.plot(
    train_sizes,
    validation_mean,
    marker="o",
    label="Validation F1"
)

plt.fill_between(
    train_sizes,
    train_mean - train_std,
    train_mean + train_std,
    alpha=0.15
)

plt.fill_between(
    train_sizes,
    validation_mean - validation_std,
    validation_mean + validation_std,
    alpha=0.15
)

plt.title("Learning Curve Analysis")
plt.xlabel("Number of Training Samples")
plt.ylabel("F1 Score")
plt.ylim(0, 1)
plt.legend()
plt.grid(True)

plt.savefig(
    "learning_curve_analysis.png",
    dpi=300,
    bbox_inches="tight"
)

print("\nGraph saved: learning_curve_analysis.png")

# ==========================================
# 8. SAVE CSV REPORT
# ==========================================

report = pd.DataFrame({
    "training_samples": train_sizes,
    "training_f1": train_mean,
    "training_std": train_std,
    "validation_f1": validation_mean,
    "validation_std": validation_std
})

report.to_csv(
    "learning_curve_report.csv",
    index=False
)

print("Report saved: learning_curve_report.csv")
print("\nLearning curve analysis completed successfully.")
