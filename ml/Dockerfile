
# syntax=docker/dockerfile:1

FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --upgrade pip \
    && pip install -r requirements.txt

COPY model_inference_api.py .
COPY edumind_student_practice_model.joblib .

EXPOSE 8001

CMD ["sh", "-c", "uvicorn model_inference_api:app --host 0.0.0.0 --port ${PORT:-8001}"]
