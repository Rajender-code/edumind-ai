
import numpy as np
import pandas as pd

# ==========================================
# EduMind AI - Student Performance Dataset
# ==========================================

students = {
    "student_id": [101, 102, 103, 104, 105, 106, 107, 108],
    "quiz_score": [90, 45, 75, 30, 85, 50, 95, 40],
    "attempts": [1, 4, 2, 5, 1, 3, 1, 4],
    "lesson_completion": [100, 40, 80, 30, 95, 50, 100, 45],
    "skill_proficiency": [92, 42, 78, 25, 88, 50, 96, 38]
}

# Create Pandas DataFrame
df = pd.DataFrame(students)

print("\n========== STUDENT DATA ==========")
print(df)

# ==========================================
# NumPy calculations
# ==========================================

scores = np.array(df["quiz_score"])

print("\n========== NUMPY ANALYSIS ==========")
print("Average quiz score:", np.mean(scores))
print("Highest quiz score:", np.max(scores))
print("Lowest quiz score:", np.min(scores))
print("Standard deviation:", round(np.std(scores), 2))

# ==========================================
# Pandas analysis
# ==========================================

print("\n========== PANDAS ANALYSIS ==========")

print("\nDataset information:")
print(df.info())

print("\nStatistical summary:")
print(df.describe())

print("\nStudents needing additional practice:")
weak_students = df[df["skill_proficiency"] < 50]

print(weak_students)

print("\n========== ANALYSIS COMPLETED ==========")



# ==========================================
# Prepare data for Machine Learning
# ==========================================

# Create target labels using a simple teaching rule
df["needs_practice"] = (
    (df["skill_proficiency"] < 50) |
    (df["lesson_completion"] < 50)
).astype(int)

# Select input features
X = df[
    [
        "quiz_score",
        "attempts",
        "lesson_completion",
        "skill_proficiency"
    ]
]

# Select prediction target
y = df["needs_practice"]

print("\n========== ML FEATURES (X) ==========")
print(X)

print("\n========== ML TARGET (y) ==========")
print(y)

print("\n========== TARGET DISTRIBUTION ==========")
print(y.value_counts())
