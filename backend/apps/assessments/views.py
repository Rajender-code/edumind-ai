from django.db import transaction
from django.db.models import Q, Sum
from django.utils import timezone

from rest_framework import generics, status, serializers
from rest_framework.exceptions import (
    PermissionDenied,
    ValidationError,
    NotFound,
)
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from rest_framework.response import Response
from rest_framework.views import APIView

from drf_spectacular.utils import extend_schema

from apps.users.permissions import (
    IsInstructorOrAdmin,
    IsStudent,
)

from apps.users.skill_service import (
    recalculate_student_skill_progress,
)

from .models import (
    Assessment,
    Question,
    AssessmentAttempt,
    Answer,
)

from .permissions import IsAssessmentInstructorOrAdmin

from .serializers import (
    AssessmentSerializer,
    QuestionSerializer,
    QuestionCreateSerializer,
    AssessmentAttemptSerializer,
    AssessmentAttemptCreateSerializer,
    AnswerSubmitSerializer,
    AssessmentGradingResultSerializer,
)


# ============================================================
# RESPONSE SERIALIZERS FOR API SCHEMA
# ============================================================

class AnswerSubmitResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    answer_id = serializers.IntegerField()
    attempt_id = serializers.IntegerField()
    question_id = serializers.IntegerField()


class AssessmentSubmissionResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    attempt_id = serializers.IntegerField()
    status = serializers.CharField()
    submitted_at = serializers.DateTimeField()


class AssessmentAutoGradeResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    result = AssessmentGradingResultSerializer()


class ManualGradeRequestSerializer(serializers.Serializer):
    answer_id = serializers.IntegerField(min_value=1)

    marks_awarded = serializers.IntegerField(
        min_value=0
    )

    instructor_feedback = serializers.CharField(
        required=False,
        allow_blank=True
    )


class ManualGradeResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    result = AssessmentGradingResultSerializer()


# ============================================================
# ASSESSMENT AVAILABILITY
# ============================================================

def models_q_available(now):
    return (
        Q(available_from__isnull=True)
        | Q(available_from__lte=now)
    ) & (
        Q(available_until__isnull=True)
        | Q(available_until__gte=now)
    )


# ============================================================
# ASSESSMENT VIEWS
# ============================================================

class AssessmentListAPIView(generics.ListAPIView):
    serializer_class = AssessmentSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        now = timezone.now()

        return Assessment.objects.filter(
            is_published=True,
            course__is_published=True
        ).filter(
            models_q_available(now)
        ).select_related(
            "course",
            "created_by"
        )


class AssessmentCreateAPIView(generics.CreateAPIView):
    queryset = Assessment.objects.all()
    serializer_class = AssessmentSerializer

    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin
    ]

    def perform_create(self, serializer):
        course = serializer.validated_data["course"]
        user = self.request.user
        profile = getattr(user, "profile", None)

        if not user.is_superuser:
            if profile is None or (
                profile.role == "instructor"
                and course.instructor_id != user.id
            ):
                raise PermissionDenied(
                    "You can only create assessments for your own courses."
                )

        serializer.save(created_by=user)


class AssessmentDetailAPIView(generics.RetrieveAPIView):
    serializer_class = AssessmentSerializer
    permission_classes = [AllowAny]
    lookup_field = "pk"

    def get_queryset(self):
        return Assessment.objects.filter(
            is_published=True,
            course__is_published=True
        ).select_related(
            "course",
            "created_by"
        )


class AssessmentUpdateAPIView(generics.UpdateAPIView):
    queryset = Assessment.objects.all()
    serializer_class = AssessmentSerializer

    permission_classes = [
        IsAuthenticated,
        IsAssessmentInstructorOrAdmin
    ]

    lookup_field = "pk"


class AssessmentDeleteAPIView(generics.DestroyAPIView):
    queryset = Assessment.objects.all()
    serializer_class = AssessmentSerializer

    permission_classes = [
        IsAuthenticated,
        IsAssessmentInstructorOrAdmin
    ]

    lookup_field = "pk"


# ============================================================
# QUESTION VIEWS
# ============================================================

class QuestionListAPIView(generics.ListAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return Question.objects.filter(
            assessment__is_published=True,
            assessment__course__is_published=True
        ).select_related(
            "assessment",
            "assessment__course"
        ).order_by("position")


class QuestionDetailAPIView(generics.RetrieveAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [AllowAny]

    queryset = Question.objects.filter(
        assessment__is_published=True,
        assessment__course__is_published=True
    ).select_related(
        "assessment",
        "assessment__course"
    )

    lookup_field = "pk"


class QuestionCreateAPIView(generics.CreateAPIView):
    serializer_class = QuestionCreateSerializer

    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin
    ]

    def perform_create(self, serializer):
        assessment = serializer.validated_data["assessment"]
        user = self.request.user
        profile = getattr(user, "profile", None)

        is_admin = (
            user.is_superuser
            or (profile and profile.role == "admin")
        )

        if not is_admin and (
            assessment.created_by_id != user.id
        ):
            raise PermissionDenied(
                "You can only add questions to your own assessments."
            )

        serializer.save()


# ============================================================
# START ASSESSMENT ATTEMPT
# ============================================================

class AssessmentAttemptStartAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsStudent
    ]

    @extend_schema(
        request=None,
        responses={201: AssessmentAttemptCreateSerializer},
        description="Start a new student assessment attempt.",
    )
    def post(self, request, assessment_id):
        with transaction.atomic():

            assessment = Assessment.objects.select_for_update().filter(
                id=assessment_id,
                is_published=True,
                course__is_published=True
            ).first()

            if assessment is None:
                raise ValidationError(
                    "Assessment not found or not available."
                )

            now = timezone.now()

            if (
                assessment.available_from
                and now < assessment.available_from
            ):
                raise ValidationError(
                    "This assessment is not available yet."
                )

            if (
                assessment.available_until
                and now > assessment.available_until
            ):
                raise ValidationError(
                    "The assessment availability period has ended."
                )

            existing_attempts = AssessmentAttempt.objects.filter(
                assessment=assessment,
                student=request.user
            )

            if existing_attempts.filter(
                status="in_progress"
            ).exists():
                raise ValidationError(
                    "You already have an active attempt. Complete it first."
                )

            attempt_count = existing_attempts.count()

            if attempt_count >= assessment.max_attempts:
                raise ValidationError(
                    "You have reached the maximum number of attempts."
                )

            attempt = AssessmentAttempt.objects.create(
                assessment=assessment,
                student=request.user,
                attempt_number=attempt_count + 1,
                status="in_progress"
            )

        serializer = AssessmentAttemptCreateSerializer(attempt)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )


# ============================================================
# STUDENT ASSESSMENT ATTEMPTS
# ============================================================

class MyAssessmentAttemptsAPIView(generics.ListAPIView):
    serializer_class = AssessmentAttemptSerializer

    permission_classes = [
        IsAuthenticated,
        IsStudent
    ]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return AssessmentAttempt.objects.none()

        return AssessmentAttempt.objects.filter(
            student=self.request.user
        ).select_related(
            "assessment",
            "student"
        ).order_by("-started_at")


class AssessmentAttemptDetailAPIView(generics.RetrieveAPIView):
    serializer_class = AssessmentAttemptSerializer

    permission_classes = [
        IsAuthenticated,
        IsStudent
    ]

    lookup_field = "pk"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return AssessmentAttempt.objects.none()

        return AssessmentAttempt.objects.filter(
            student=self.request.user
        ).select_related(
            "assessment",
            "student"
        )


# ============================================================
# SUBMIT ANSWER
# ============================================================

class AnswerSubmitAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsStudent
    ]

    @extend_schema(
        request=AnswerSubmitSerializer,
        responses={
            200: AnswerSubmitResponseSerializer,
            201: AnswerSubmitResponseSerializer,
        },
        description="Save an answer for an assessment question.",
    )
    def post(self, request, attempt_id):
        with transaction.atomic():

            attempt = AssessmentAttempt.objects.select_for_update().filter(
                id=attempt_id,
                student=request.user
            ).first()

            if attempt is None:
                raise NotFound(
                    "Assessment attempt not found."
                )

            if attempt.status != "in_progress":
                raise ValidationError(
                    "This assessment attempt has already been submitted."
                )

            serializer = AnswerSubmitSerializer(
                data=request.data,
                context={"attempt": attempt}
            )

            serializer.is_valid(raise_exception=True)

            question = serializer.validated_data["question"]

            answer, created = Answer.objects.update_or_create(
                attempt=attempt,
                question=question,
                defaults={
                    "answer_text": serializer.validated_data.get(
                        "answer_text", ""
                    ),
                    "selected_options": serializer.validated_data.get(
                        "selected_options", []
                    ),
                }
            )

        return Response(
            {
                "message": "Answer saved successfully.",
                "answer_id": answer.id,
                "attempt_id": attempt.id,
                "question_id": question.id,
            },
            status=(
                status.HTTP_201_CREATED
                if created
                else status.HTTP_200_OK
            )
        )


# ============================================================
# SUBMIT ASSESSMENT
# ============================================================

class AssessmentAttemptSubmitAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsStudent
    ]

    @extend_schema(
        request=None,
        responses={
            200: AssessmentSubmissionResponseSerializer
        },
        description="Submit an assessment attempt.",
    )
    def post(self, request, attempt_id):
        with transaction.atomic():

            attempt = AssessmentAttempt.objects.select_for_update().filter(
                id=attempt_id,
                student=request.user
            ).first()

            if attempt is None:
                raise NotFound(
                    "Assessment attempt not found."
                )

            if attempt.status != "in_progress":
                raise ValidationError(
                    "This assessment has already been submitted."
                )

            attempt.status = "submitted"
            attempt.submitted_at = timezone.now()

            attempt.save(
                update_fields=[
                    "status",
                    "submitted_at"
                ]
            )

        return Response(
            {
                "message": "Assessment submitted successfully.",
                "attempt_id": attempt.id,
                "status": attempt.status,
                "submitted_at": attempt.submitted_at,
            },
            status=status.HTTP_200_OK
        )


# ============================================================
# ANSWER NORMALIZATION
# ============================================================

def normalize_answer(value):
    if value is None:
        return []

    if isinstance(value, dict):
        if "value" in value:
            return normalize_answer(value["value"])

        return sorted(
            str(item).strip().casefold()
            for item in value.values()
        )

    if isinstance(value, (list, tuple, set)):
        normalized = []

        for item in value:
            normalized.extend(
                normalize_answer(item)
            )

        return sorted(normalized)

    return [
        str(value).strip().casefold()
    ]


# ============================================================
# AUTOMATIC STUDENT SKILL PROGRESS
# ============================================================

def update_student_skill_progress(student):
    """
    Recalculate student skill progress using both normal
    assessments and graded AI practice quizzes.
    """
    return recalculate_student_skill_progress(student)


# ============================================================
# AUTOMATIC ASSESSMENT GRADING
# ============================================================

class AssessmentAutoGradeAPIView(APIView):
    permission_classes = [
        IsAuthenticated,
        IsStudent
    ]

    @extend_schema(
        request=None,
        responses={
            200: AssessmentAutoGradeResponseSerializer
        },
        description="Automatically grade objective assessment questions.",
    )
    def post(self, request, attempt_id):
        with transaction.atomic():

            attempt = AssessmentAttempt.objects.select_for_update().filter(
                id=attempt_id,
                student=request.user
            ).select_related(
                "assessment",
                "student"
            ).first()

            if attempt is None:
                raise NotFound(
                    "Assessment attempt not found."
                )

            if attempt.status == "in_progress":
                raise ValidationError(
                    "Submit your assessment before requesting grading."
                )

            if attempt.status == "graded":
                raise ValidationError(
                    "This assessment has already been graded."
                )

            questions = Question.objects.filter(
                assessment=attempt.assessment
            )

            total_marks = questions.aggregate(
                total=Sum("marks")
            )["total"] or 0

            answers = Answer.objects.filter(
                attempt=attempt
            ).select_related(
                "question"
            )

            answer_map = {
                answer.question_id: answer
                for answer in answers
            }

            score = 0
            manual_grading_required = False

            for question in questions:
                answer = answer_map.get(question.id)

                if answer is None:
                    continue

                if question.question_type in [
                    "multiple_choice",
                    "true_false"
                ]:
                    submitted_answer = (
                        answer.selected_options
                        if answer.selected_options
                        else answer.answer_text
                    )

                    correct_answer = question.correct_answer

                    is_correct = (
                        normalize_answer(submitted_answer)
                        == normalize_answer(correct_answer)
                    )

                    marks_awarded = (
                        question.marks
                        if is_correct
                        else 0
                    )

                    answer.is_correct = is_correct
                    answer.marks_awarded = marks_awarded

                    answer.save(
                        update_fields=[
                            "is_correct",
                            "marks_awarded"
                        ]
                    )

                    score += marks_awarded

                else:
                    manual_grading_required = True

                    answer.is_correct = None
                    answer.marks_awarded = 0

                    answer.save(
                        update_fields=[
                            "is_correct",
                            "marks_awarded"
                        ]
                    )

            attempt.total_marks = total_marks
            attempt.score = score

            if not manual_grading_required:
                attempt.status = "graded"
                attempt.graded_at = timezone.now()

                attempt.save(
                    update_fields=[
                        "total_marks",
                        "score",
                        "status",
                        "graded_at"
                    ]
                )

                update_student_skill_progress(
                    attempt.student
                )

                message = (
                    "Assessment graded successfully. "
                    "Student skill progress updated."
                )

            else:
                attempt.save(
                    update_fields=[
                        "total_marks",
                        "score"
                    ]
                )

                message = (
                    "Objective questions graded. "
                    "Manual grading is still required for written questions. "
                    "Skill progress will update after the entire attempt is graded."
                )

        result = AssessmentGradingResultSerializer(attempt)

        return Response(
            {
                "message": message,
                "result": result.data
            },
            status=status.HTTP_200_OK
        )


# ============================================================
# INSTRUCTOR MANUAL GRADING
# ============================================================

class AssessmentManualGradeAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsInstructorOrAdmin
    ]

    @extend_schema(
        request=ManualGradeRequestSerializer,
        responses={
            200: ManualGradeResponseSerializer
        },
        description=(
            "Allow the assessment owner or an admin "
            "to manually grade written answers."
        ),
    )
    def post(self, request, attempt_id):

        with transaction.atomic():

            attempt = (
                AssessmentAttempt.objects
                .select_for_update()
                .select_related(
                    "assessment",
                    "student"
                )
                .filter(id=attempt_id)
                .first()
            )

            if attempt is None:
                raise NotFound(
                    "Assessment attempt not found."
                )

            user = request.user
            profile = getattr(user, "profile", None)

            is_admin = (
                user.is_superuser
                or (
                    profile is not None
                    and profile.role == "admin"
                )
            )

            is_assessment_owner = (
                profile is not None
                and profile.role == "instructor"
                and attempt.assessment.created_by_id == user.id
            )

            if not (is_admin or is_assessment_owner):
                raise PermissionDenied(
                    "You can only grade your own assessments."
                )

            if attempt.status == "in_progress":
                raise ValidationError(
                    "The student must submit the assessment first."
                )

            if attempt.status == "graded":
                raise ValidationError(
                    "This assessment attempt is already fully graded."
                )

            serializer = ManualGradeRequestSerializer(
                data=request.data
            )

            serializer.is_valid(
                raise_exception=True
            )

            answer_id = serializer.validated_data["answer_id"]

            answer = (
                Answer.objects
                .select_for_update()
                .select_related("question")
                .filter(
                    id=answer_id,
                    attempt=attempt
                )
                .first()
            )

            if answer is None:
                raise NotFound(
                    "Answer not found in this assessment attempt."
                )

            if answer.question.question_type not in [
                "short_answer",
                "essay"
            ]:
                raise ValidationError(
                    "Only written answers can be manually graded."
                )

            marks_awarded = serializer.validated_data[
                "marks_awarded"
            ]

            if marks_awarded > answer.question.marks:
                raise ValidationError({
                    "marks_awarded": (
                        f"Maximum marks for this question are "
                        f"{answer.question.marks}."
                    )
                })

            answer.marks_awarded = marks_awarded

            answer.is_correct = (
                marks_awarded == answer.question.marks
            )

            answer.instructor_feedback = (
                serializer.validated_data.get(
                    "instructor_feedback",
                    ""
                )
            )

            answer.save(
                update_fields=[
                    "marks_awarded",
                    "is_correct",
                    "instructor_feedback",
                    "answered_at"
                ]
            )

            pending_written_answers = Answer.objects.filter(
                attempt=attempt,
                question__question_type__in=[
                    "short_answer",
                    "essay"
                ],
                is_correct__isnull=True
            ).exists()

            attempt.score = (
                Answer.objects
                .filter(attempt=attempt)
                .aggregate(
                    total=Sum("marks_awarded")
                )["total"] or 0
            )

            if not pending_written_answers:

                attempt.status = "graded"
                attempt.graded_at = timezone.now()

                attempt.save(
                    update_fields=[
                        "score",
                        "status",
                        "graded_at"
                    ]
                )

                update_student_skill_progress(
                    attempt.student
                )

                message = (
                    "All submitted written answers have been graded. "
                    "Assessment grading is complete and student skill "
                    "progress has been updated."
                )

            else:

                attempt.save(
                    update_fields=["score"]
                )

                message = (
                    "Answer graded successfully. "
                    "Other written answers are still awaiting grading."
                )

        result = AssessmentGradingResultSerializer(
            attempt
        )

        return Response(
            {
                "message": message,
                "result": result.data
            },
            status=status.HTTP_200_OK
        )