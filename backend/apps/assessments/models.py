
from django.db import models
from django.conf import settings
from django.db.models import Q
from django.core.validators import MinValueValidator, MaxValueValidator


class Assessment(models.Model):
    TYPE_CHOICES = [
        ("quiz", "Quiz"),
        ("exam", "Exam"),
        ("practice", "Practice Test"),
    ]

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.PROTECT,
        related_name="assessments"
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_assessments"
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    assessment_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default="quiz"
    )

    time_limit_minutes = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )

    max_attempts = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    pass_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=40.00,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    is_published = models.BooleanField(default=False, db_index=True)
    available_from = models.DateTimeField(null=True, blank=True)
    available_until = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(pass_percentage__gte=0) & Q(pass_percentage__lte=100),
                name="assessment_pass_percentage_valid"
            ),
            models.CheckConstraint(
                condition=Q(max_attempts__gte=1),
                name="assessment_max_attempts_min_1"
            ),
        ]
        indexes = [
            models.Index(
                fields=["course", "is_published"],
                name="assess_course_pub_idx"
            )
        ]

    def __str__(self):
        return self.title


class Question(models.Model):
    QUESTION_TYPES = [
        ("multiple_choice", "Multiple Choice"),
        ("true_false", "True or False"),
        ("short_answer", "Short Answer"),
        ("essay", "Essay"),
    ]

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    question_text = models.TextField()
    skill_name = models.CharField(
    max_length=100,
    blank=True,
    default="",
    db_index=True,
    help_text="Skill or topic tested by this question."
)

    question_type = models.CharField(
        max_length=30,
        choices=QUESTION_TYPES,
        default="multiple_choice"
    )

    # Example: ["Python", "Java", "C++", "JavaScript"]
    options = models.JSONField(default=list, blank=True)

    # Keep this field private in student-facing API responses.
    correct_answer = models.JSONField(default=dict)

    explanation = models.TextField(blank=True)

    marks = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    position = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "position"],
                name="unique_question_position"
            ),
            models.CheckConstraint(
                condition=Q(position__gte=1),
                name="question_position_min_1"
            ),
            models.CheckConstraint(
                condition=Q(marks__gte=1),
                name="question_marks_min_1"
            ),
        ]
        indexes = [
            models.Index(
                fields=["assessment", "position"],
                name="question_assess_pos_idx"
            )
        ]

    def __str__(self):
        return f"{self.assessment.title} - Question {self.position}"


class AssessmentAttempt(models.Model):
    STATUS_CHOICES = [
        ("in_progress", "In Progress"),
        ("submitted", "Submitted"),
        ("graded", "Graded"),
    ]

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.PROTECT,
        related_name="attempts"
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="assessment_attempts"
    )

    attempt_number = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="in_progress",
        db_index=True
    )

    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    graded_at = models.DateTimeField(null=True, blank=True)

    # Store marks as a snapshot for this attempt.
    total_marks = models.PositiveIntegerField(default=0)
    score = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-started_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["assessment", "student", "attempt_number"],
                name="unique_assessment_student_attempt"
            ),
            models.CheckConstraint(
                condition=Q(attempt_number__gte=1),
                name="attempt_number_min_1"
            ),
            models.CheckConstraint(
                condition=Q(score__gte=0),
                name="attempt_score_nonnegative"
            ),
            models.CheckConstraint(
                condition=Q(total_marks__gte=0),
                name="attempt_total_marks_nonnegative"
            ),
        ]
        indexes = [
            models.Index(
                fields=["student", "status"],
                name="attempt_student_status_idx"
            )
        ]

    def __str__(self):
        return (
            f"{self.student.username} - "
            f"{self.assessment.title} - Attempt {self.attempt_number}"
        )


class Answer(models.Model):
    attempt = models.ForeignKey(
        AssessmentAttempt,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.PROTECT,
        related_name="answers"
    )

    answer_text = models.TextField(blank=True)
    selected_options = models.JSONField(default=list, blank=True)

    is_correct = models.BooleanField(null=True, blank=True)
    marks_awarded = models.PositiveIntegerField(default=0)
    instructor_feedback = models.TextField(
    blank=True,
    default=""
)

    answered_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="unique_answer_per_attempt_question"
            ),
            models.CheckConstraint(
                condition=Q(marks_awarded__gte=0),
                name="answer_marks_nonnegative"
            ),
        ]
        indexes = [
            models.Index(
                fields=["attempt", "question"],
                name="answer_attempt_question_idx"
            )
        ]

    def __str__(self):
        return (
            f"{self.attempt.student.username} - "
            f"Question {self.question.position}"
        )
