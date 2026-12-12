
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# Generate reproducible simulated data
np.random.seed(42)

n = 1000


df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "attempts": np.random.randint(1, 7, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "skill_proficiency": np.random.randint(20, 101, n)
})

risk_score = (
    0.45 * (100 - df["quiz_score"]) / 100
    + 0.25 * (100 - df["lesson_completion"]) / 100
    + 0.20 * (100 - df["skill_proficiency"]) / 100
    + 0.10 * (df["attempts"] - 1) / 5
)

probability = 1 / (1 + np.exp(-10 * (risk_score - 0.45)))

df["needs_practice"] = (
    np.random.random(n) < probability
).astype(int)

X = df.drop(columns="needs_practice")
y = df["needs_practice"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Define models
models = {
    "Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(max_iter=1000))
    ]),

    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        max_depth=6,
        random_state=42
    )
}

results = []

for name, model in models.items():

    # Train
    model.fit(X_train, y_train)

    # Predict
    predictions = model.predict(X_test)

    # Cross-validation
    cv_scores = cross_val_score(
        model,
        X_train,
        y_train,
        cv=5,
        scoring="accuracy"
    )

    results.append({
        "Model": name,
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(y_test, predictions, zero_division=0),
        "Recall": recall_score(y_test, predictions, zero_division=0),
        "F1 Score": f1_score(y_test, predictions, zero_division=0),
        "CV Accuracy": cv_scores.mean()
    })

# Display comparison
results_df = pd.DataFrame(results)

print("\n========== MODEL COMPARISON ==========")
print(results_df.to_string(index=False))

print("\n========== BEST TEST ACCURACY ==========")
best_model = results_df.loc[results_df["Accuracy"].idxmax()]
print(best_model)
