
from rest_framework import serializers

from .models import StudentPredictionHistory


class StudentPredictionSerializer(serializers.Serializer):

    quiz_score = serializers.FloatField(
        min_value=0,
        max_value=100
    )

    lesson_completion = serializers.FloatField(
        min_value=0,
        max_value=100
    )

    skill_proficiency = serializers.FloatField(
        min_value=0,
        max_value=100
    )

    study_hours = serializers.FloatField(
        min_value=0,
        max_value=24
    )

    attempts = serializers.IntegerField(
        min_value=0,
        max_value=100
    )


class StudentPredictionHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = StudentPredictionHistory
        fields = [
            "id",
            "quiz_score",
            "lesson_completion",
            "skill_proficiency",
            "study_hours",
            "attempts",
            "prediction",
            "result",
            "needs_practice_probability",
            "created_at",
        ]

        read_only_fields = fields
