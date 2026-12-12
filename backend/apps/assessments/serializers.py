
from rest_framework import serializers

from drf_spectacular.utils import extend_schema_field

from .models import (
    Answer,
    Assessment,
    AssessmentAttempt,
    Question,
)


class AssessmentSerializer(serializers.ModelSerializer):

    course_title = serializers.CharField(
        source="course.title",
        read_only=True
    )

    instructor_username = serializers.CharField(
        source="created_by.username",
        read_only=True
    )

    class Meta:
        model = Assessment
        fields = [
            "id",
            "course",
            "course_title",
            "created_by",
            "instructor_username",
            "title",
            "description",
            "assessment_type",
            "time_limit_minutes",
            "max_attempts",
            "pass_percentage",
            "is_published",
            "available_from",
            "available_until",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_by",
            "course_title",
            "instructor_username",
            "created_at",
            "updated_at",
        ]


class QuestionSerializer(serializers.ModelSerializer):
    """Student-facing question serializer."""

    class Meta:
        model = Question
        fields = [
            "id",
            "assessment",
            "question_text",
            "skill_name",
            "question_type",
            "options",
            "marks",
            "position",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class QuestionCreateSerializer(serializers.ModelSerializer):
    """Instructor-facing question creation serializer."""

    class Meta:
        model = Question
        fields = [
            "id",
            "assessment",
            "question_text",
            "skill_name",
            "question_type",
            "options",
            "correct_answer",
            "explanation",
            "marks",
            "position",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class AssessmentAttemptSerializer(serializers.ModelSerializer):

    assessment_title = serializers.CharField(
        source="assessment.title",
        read_only=True
    )

    student_username = serializers.CharField(
        source="student.username",
        read_only=True
    )

    class Meta:
        model = AssessmentAttempt
        fields = [
            "id",
            "assessment",
            "assessment_title",
            "student",
            "student_username",
            "attempt_number",
            "status",
            "started_at",
            "submitted_at",
            "graded_at",
            "total_marks",
            "score",
        ]

        read_only_fields = [
            "id",
            "student",
            "student_username",
            "attempt_number",
            "status",
            "started_at",
            "submitted_at",
            "graded_at",
            "total_marks",
            "score",
        ]


class AssessmentAttemptCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = AssessmentAttempt
        fields = [
            "id",
            "assessment",
            "attempt_number",
            "status",
            "started_at",
            "submitted_at",
            "graded_at",
            "total_marks",
            "score",
        ]

        read_only_fields = [
            "id",
            "attempt_number",
            "status",
            "started_at",
            "submitted_at",
            "graded_at",
            "total_marks",
            "score",
        ]


class AnswerSubmitSerializer(serializers.ModelSerializer):
    """Validates a student's submitted answer."""

    class Meta:
        model = Answer
        fields = [
            "id",
            "attempt",
            "question",
            "answer_text",
            "selected_options",
            "answered_at",
        ]

        read_only_fields = [
            "id",
            "attempt",
            "answered_at",
        ]

    def validate(self, attrs):

        attempt = self.context["attempt"]
        question = attrs["question"]

        if attempt.status != "in_progress":
            raise serializers.ValidationError(
                "You cannot answer a submitted assessment."
            )

        if question.assessment_id != attempt.assessment_id:
            raise serializers.ValidationError(
                "This question does not belong to your assessment."
            )

        return attrs


class AssessmentGradingResultSerializer(serializers.ModelSerializer):

    percentage = serializers.SerializerMethodField()
    passed = serializers.SerializerMethodField()

    assessment_title = serializers.CharField(
        source="assessment.title",
        read_only=True
    )

    class Meta:
        model = AssessmentAttempt
        fields = [
            "id",
            "assessment",
            "assessment_title",
            "student",
            "attempt_number",
            "status",
            "total_marks",
            "score",
            "percentage",
            "passed",
            "submitted_at",
            "graded_at",
        ]

        read_only_fields = fields

    @extend_schema_field(serializers.FloatField())
    def get_percentage(self, obj):

        if not obj.total_marks:
            return 0

        return round(
            (obj.score / obj.total_marks) * 100,
            2
        )

    @extend_schema_field(serializers.BooleanField())
    def get_passed(self, obj):

        if not obj.total_marks:
            return False

        percentage = (
            obj.score / obj.total_marks
        ) * 100

        return percentage >= obj.assessment.pass_percentage
