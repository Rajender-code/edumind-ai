
import numpy as np
import pandas as pd

np.random.seed(42)

n = 1000

df = pd.DataFrame({
    "quiz_score": np.random.randint(20, 101, n),
    "lesson_completion": np.random.randint(20, 101, n),
    "study_hours": np.random.uniform(1, 10, n).round(2),
    "attempts": np.random.randint(1, 8, n),
    "quizzes_attempted": np.random.randint(1, 15, n),
    "quizzes_failed": np.random.randint(0, 6, n)
})

# Create new features
df["average_performance"] = (
    df["quiz_score"] + df["lesson_completion"]
) / 2

df["learning_efficiency"] = (
    df["average_performance"] / df["study_hours"]
)

df["quiz_failure_rate"] = (
    df["quizzes_failed"] /
    df["quizzes_attempted"].clip(lower=1)
)

df["study_consistency"] = (
    df["study_hours"] / df["attempts"]
)

print("\n========== FEATURE ENGINEERING ==========")

print("\nOriginal features:")
print([
    "quiz_score",
    "lesson_completion",
    "study_hours",
    "attempts",
    "quizzes_attempted",
    "quizzes_failed"
])

print("\nNew engineered features:")
print([
    "average_performance",
    "learning_efficiency",
    "quiz_failure_rate",
    "study_consistency"
])

print("\nDataset preview:")
print(df.head().round(2))

print("\nDataset shape:", df.shape)

print("\nMissing values:")
print(df.isnull().sum())

print("\nFeature engineering completed successfully.")
