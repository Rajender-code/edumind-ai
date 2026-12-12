
from django.db import models
from django.conf import settings


class Conversation(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_conversations",
    )

    title = models.CharField(
        max_length=200,
        default="New Chat",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.title} - {self.user}"


class ChatMessage(models.Model):

    ROLE_CHOICES = [
        ("user", "User"),
        ("assistant", "Assistant"),
    ]

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
    )

    content = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.role} message - Conversation {self.conversation_id}"


class AIPracticeQuiz(models.Model):

    DIFFICULTY_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    STATUS_CHOICES = [
        ("in_progress", "In Progress"),
        ("graded", "Graded"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ai_practice_quizzes",
    )

    title = models.CharField(
        max_length=200,
        default="AI Practice Quiz",
    )

    topic = models.CharField(
        max_length=200,
    )

    skill_name = models.CharField(
        max_length=150,
        blank=True,
        default="",
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default="beginner",
    )

    # Contains the original questions and private answer key.
    questions = models.JSONField(
        default=list,
    )

    # Stores the student's submitted option indexes.
    answers = models.JSONField(
        default=dict,
        blank=True,
    )

    score = models.PositiveSmallIntegerField(
        default=0,
    )

    total_questions = models.PositiveSmallIntegerField(
        default=0,
    )

    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="in_progress",
        db_index=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["user", "status"],
                name="aiquiz_user_status_idx",
            ),
            models.Index(
                fields=["user", "skill_name"],
                name="aiquiz_user_skill_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.user.username} - "
            f"{self.topic} - {self.difficulty}"
        )
