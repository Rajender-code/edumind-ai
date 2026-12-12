
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class StudentPredictionHistory(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ml_prediction_history"
    )

    quiz_score = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    lesson_completion = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    skill_proficiency = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    study_hours = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(24)
        ]
    )

    attempts = models.PositiveIntegerField()

    prediction = models.IntegerField()

    result = models.CharField(
        max_length=100
    )

    needs_practice_probability = models.FloatField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(1)
        ]
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["student", "-created_at"],
                name="ml_student_date_idx"
            )
        ]

        verbose_name = "Student Prediction History"
        verbose_name_plural = "Student Prediction Histories"

    def __str__(self):
        return (
            f"{self.student.username} - "
            f"{self.result} - "
            f"{self.created_at}"
        )
