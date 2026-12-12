
from django.db import models
from django.conf import settings
from django.db.models import Q

from apps.courses.models import Course


class Enrollment(models.Model):

    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="course_enrollments"
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="enrollments"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="active",
        db_index=True
    )

    enrolled_at = models.DateTimeField(
        auto_now_add=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ["-enrolled_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["student", "course"],
                name="unique_student_course_enrollment"
            ),
        ]

        indexes = [
            models.Index(
                fields=["student", "status"],
                name="enroll_student_status_idx"
            ),
            models.Index(
                fields=["course", "status"],
                name="enroll_course_status_idx"
            ),
        ]

    def __str__(self):
        return (
            f"{self.student.username} - "
            f"{self.course.title} - {self.status}"
        )
