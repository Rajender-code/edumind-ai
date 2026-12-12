
import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# ==========================================
# 1. LOAD SAVED MODEL
# ==========================================

MODEL_PATH = "edumind_student_practice_model.joblib"

try:
    model = joblib.load(MODEL_PATH)
    print("EduMind ML model loaded successfully.")

except FileNotFoundError:
    raise RuntimeError(
        f"Model file not found: {MODEL_PATH}"
    )


# ==========================================
# 2. CREATE FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="EduMind ML Inference API",
    description="Predict whether a student needs additional practice.",
    version="1.0.0"
)


# ==========================================
# 3. DEFINE INPUT DATA
# ==========================================

class StudentData(BaseModel):

    quiz_score: float = Field(ge=0, le=100)
    lesson_completion: float = Field(ge=0, le=100)
    skill_proficiency: float = Field(ge=0, le=100)
    study_hours: float = Field(ge=0, le=24)
    attempts: int = Field(ge=0, le=100)


# ==========================================
# 4. HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to EduMind ML Inference API",
        "status": "running"
    }


# ==========================================
# 5. HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "model_loaded": model is not None
    }


# ==========================================
# 6. STUDENT PREDICTION ENDPOINT
# ==========================================

@app.post("/predict")
def predict_student(data: StudentData):

    try:

        student = pd.DataFrame([{
            "quiz_score": data.quiz_score,
            "lesson_completion": data.lesson_completion,
            "skill_proficiency": data.skill_proficiency,
            "study_hours": data.study_hours,
            "attempts": data.attempts
        }])

        prediction = int(model.predict(student)[0])

        probabilities = model.predict_proba(student)[0]

        positive_index = list(model.classes_).index(1)

        probability = float(probabilities[positive_index])

        return {
            "prediction": prediction,
            "result": (
                "Needs Practice"
                if prediction == 1
                else "No Practice Flag"
            ),
            "needs_practice_probability": round(
                probability, 4
            )
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail="Prediction failed."
        ) from error
