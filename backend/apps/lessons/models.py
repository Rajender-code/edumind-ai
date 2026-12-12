
from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator

from apps.courses.models import Course
from django.conf import settings

class Lesson(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="lessons"
    )

    title = models.CharField(
        max_length=200
    )

    slug = models.SlugField(
        max_length=220
    )

    content = models.TextField()

    video_url = models.URLField(
        blank=True
    )

    position = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    duration_minutes = models.PositiveIntegerField(
        default=10
    )

    is_preview = models.BooleanField(
        default=False
    )

    is_published = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["position"]

        constraints = [
            models.UniqueConstraint(
                fields=["course", "slug"],
                name="unique_lesson_slug_per_course"
            ),
            models.UniqueConstraint(
                fields=["course", "position"],
                name="unique_lesson_position_per_course"
            ),
            models.CheckConstraint(
                condition=Q(position__gte=1),
                name="lesson_position_min_1"
            ),
            models.CheckConstraint(
                condition=Q(duration_minutes__gte=1),
                name="lesson_duration_min_1"
            ),
        ]

        indexes = [
            models.Index(
                fields=["course", "is_published", "position"],
                name="lesson_course_pub_pos_idx"
            )
        ]

    def __str__(self):
        return f"{self.course.title} - {self.title}"



class LessonProgress(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lesson_progress"
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="student_progress"
    )

    is_completed = models.BooleanField(
        default=False,
        db_index=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    last_accessed_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-last_accessed_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["student", "lesson"],
                name="unique_student_lesson_progress"
            )
        ]

        indexes = [
            models.Index(
                fields=["student", "is_completed"],
                name="lesson_student_completed_idx"
            )
        ]

    def __str__(self):
        return (
            f"{self.student.username} - "
            f"{self.lesson.title} - "
            f"{'Completed' if self.is_completed else 'In Progress'}"
        )
