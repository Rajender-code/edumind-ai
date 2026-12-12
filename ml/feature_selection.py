
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import (
    SelectKBest,
    f_classif,
    mutual_info_classif
)
from sklearn.metrics import accuracy_score, classification_report

np.random.seed(42)

# Generate simulated student data
n = 1000

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "study_hours": np.random.uniform(1, 10, n),
    "attempts": np.random.randint(1, 8, n)
})

# Create a simulated target
risk_score = (
    (100 - df["quiz_score"]) * 0.45
    + (100 - df["lesson_completion"]) * 0.35
    + (10 - df["study_hours"]) * 1.5
    + df["attempts"] * 2
)

df["needs_practice"] = (
    risk_score > risk_score.median()
).astype(int)

X = df.drop(columns=["needs_practice"])
y = df["needs_practice"]

# Split data before feature selection
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Select top 3 features using ANOVA
selector = SelectKBest(
    score_func=f_classif,
    k=3
)

X_train_selected = selector.fit_transform(X_train, y_train)
X_test_selected = selector.transform(X_test)

selected_features = X.columns[selector.get_support()]

print("\n========== FEATURE SELECTION ==========")

print("\nOriginal features:")
print(list(X.columns))

print("\nSelected top 3 features:")
print(list(selected_features))

print("\nANOVA feature scores:")
for name, score in zip(X.columns, selector.scores_):
    print(f"{name}: {score:.3f}")

# Train model using selected features
model = RandomForestClassifier(
    n_estimators=150,
    random_state=42
)

model.fit(X_train_selected, y_train)

predictions = model.predict(X_test_selected)

print("\n========== MODEL EVALUATION ==========")
print("Accuracy:", round(accuracy_score(y_test, predictions), 3))

print("\nClassification Report:")
print(classification_report(y_test, predictions))

# Mutual information analysis
mi_scores = mutual_info_classif(
    X_train,
    y_train,
    random_state=42
)

mi_results = pd.Series(
    mi_scores,
    index=X.columns
).sort_values(ascending=False)

print("\n========== MUTUAL INFORMATION ==========")
print(mi_results.round(4))

print("\nFeature selection completed successfully.")
