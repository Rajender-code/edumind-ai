
from django.contrib import admin
from .models import Lesson


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "title",
        "course",
        "position",
        "duration_minutes",
        "is_preview",
        "is_published",
    )

    list_filter = (
        "course",
        "is_preview",
        "is_published",
    )

    search_fields = (
        "title",
        "content",
        "course__title",
    )

    prepopulated_fields = {
        "slug": ("title",)
    }

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("course", "position")
