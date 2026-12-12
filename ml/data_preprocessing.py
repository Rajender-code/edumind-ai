
import pandas as pd
import numpy as np

from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline

# Sample educational dataset with missing values
data = {
    "quiz_score": [90, 45, np.nan, 70, 85, 50],
    "lesson_completion": [100, 40, 80, np.nan, 95, 50],
    "attempts": [1, 4, 2, 3, np.nan, 5],
    "skill_level": [
        "Advanced",
        "Beginner",
        "Intermediate",
        "Beginner",
        np.nan,
        "Intermediate"
    ],
    "needs_practice": [0, 1, 0, 0, 0, 1]
}

df = pd.DataFrame(data)

print("\n========== ORIGINAL DATA ==========")
print(df)

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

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

X = df.drop(columns="needs_practice")
y = df["needs_practice"]

X_processed = preprocessor.fit_transform(X)

feature_names = preprocessor.get_feature_names_out()

processed_df = pd.DataFrame(
    X_processed,
    columns=feature_names
)

print("\n========== PROCESSED DATA ==========")
print(processed_df.round(2))

print("\n========== FINAL DATA CHECK ==========")
print("Missing values:", processed_df.isnull().sum().sum())
print("Total processed features:", processed_df.shape[1])
print("Target values:", y.tolist())
