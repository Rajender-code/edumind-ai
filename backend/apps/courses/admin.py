
from django.contrib import admin
from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "title",
        "instructor",
        "category",
        "difficulty",
        "price",
        "is_published",
        "created_at",
    )

    list_filter = (
        "category",
        "difficulty",
        "is_published",
    )

    search_fields = (
        "title",
        "description",
        "instructor__username",
    )

    prepopulated_fields = {
        "slug": ("title",)
    }

    readonly_fields = (
        "created_at",
        "updated_at",
    )
