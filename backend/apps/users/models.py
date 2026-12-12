
# ============================
# apps/users/models.py
# ============================

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q


# ============================
# USER PROFILE MODEL
# ============================

class UserProfile(models.Model):

    ROLE_CHOICES = [
        ("student", "Student"),
        ("instructor", "Instructor"),
        ("admin", "Administrator"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="student"
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    bio = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["role"],
                name="userprofile_role_idx"
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.role}"


# ============================
# STUDENT LEARNING GOAL MODEL
# ============================

class StudentLearningGoal(models.Model):

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
    ]

    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
        ("paused", "Paused"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learning_goals"
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    target_skill = models.CharField(
        max_length=150,
        blank=True
    )

    target_date = models.DateField(
        null=True,
        blank=True
    )

    weekly_study_hours = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="medium"
    )

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default="active"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-created_at"]

        verbose_name = "Student Learning Goal"

        verbose_name_plural = "Student Learning Goals"

    def __str__(self):
        return f"{self.title} - {self.user.username}"


# ============================
# STUDENT SKILL TRACKING MODEL
# ============================

class StudentSkill(models.Model):

    SKILL_STATUS_CHOICES = [
        ("beginner", "Beginner"),
        ("developing", "Developing"),
        ("proficient", "Proficient"),
        ("strong", "Strong"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tracked_skills"
    )

    skill_name = models.CharField(
        max_length=150
    )

    proficiency_score = models.PositiveSmallIntegerField(
        default=0,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ]
    )

    questions_attempted = models.PositiveIntegerField(
        default=0
    )

    correct_answers = models.PositiveIntegerField(
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=SKILL_STATUS_CHOICES,
        default="beginner"
    )

    last_assessed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = [
            "-proficiency_score",
            "skill_name"
        ]

        constraints = [

            models.UniqueConstraint(
                fields=["user", "skill_name"],
                name="unique_user_tracked_skill"
            ),

            models.CheckConstraint(
                condition=(
                    Q(proficiency_score__gte=0) &
                    Q(proficiency_score__lte=100)
                ),
                name="student_skill_score_valid"
            ),

            models.CheckConstraint(
                condition=Q(
                    correct_answers__lte=models.F(
                        "questions_attempted"
                    )
                ),
                name="student_skill_correct_not_over_attempted"
            ),
        ]

    # ============================
    # AUTOMATIC SKILL STATUS
    # ============================

    def save(self, *args, **kwargs):

        # Calculate status from proficiency score.

        if self.proficiency_score < 30:
            self.status = "beginner"

        elif self.proficiency_score < 60:
            self.status = "developing"

        elif self.proficiency_score < 85:
            self.status = "proficient"

        else:
            self.status = "strong"

        # Ensure status is persisted when update_fields is used.

        update_fields = kwargs.get("update_fields")

        if update_fields is not None:

            kwargs["update_fields"] = (
                set(update_fields) | {"status"}
            )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} - {self.skill_name}"
