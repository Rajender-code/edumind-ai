
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report
)

np.random.seed(42)

n = 1000

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "attempts": np.random.randint(1, 7, n),
    "skill_level": np.random.choice(
        ["Beginner", "Intermediate", "Advanced"],
        n
    )
})

risk_score = (
    0.45 * (100 - df["quiz_score"]) / 100
    + 0.25 * (100 - df["lesson_completion"]) / 100
    + 0.20 * (100 - df["quiz_score"]) / 100
    + 0.10 * (df["attempts"] - 1) / 5
)

probability = 1 / (1 + np.exp(-10 * (risk_score - 0.45)))

df["needs_practice"] = (
    np.random.random(n) < probability
).astype(int)

# Introduce missing values in features
for column in ["quiz_score", "lesson_completion", "attempts"]:
    missing_indices = df.sample(frac=0.05, random_state=42).index
    df.loc[missing_indices, column] = np.nan

X = df.drop(columns="needs_practice")
y = df["needs_practice"]

numeric_features = [
    "quiz_score",
    "lesson_completion",
    "attempts"
]

categorical_features = ["skill_level"]

numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, numeric_features),
    ("categorical", categorical_pipeline, categorical_features)
])

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", LogisticRegression(max_iter=1000))
])

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Fit preprocessing and model using training data only
model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("\n========== PREPROCESSING PIPELINE RESULTS ==========")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nAccuracy:", accuracy_score(y_test, predictions))

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\n========== MISSING VALUES ==========")
print("Training missing values:", X_train.isnull().sum().sum())
print("Testing missing values:", X_test.isnull().sum().sum())

print("\n========== PIPELINE STEPS ==========")
print(model.named_steps.keys())
