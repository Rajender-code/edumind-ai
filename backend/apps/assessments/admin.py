from django.contrib import admin

from .models import Assessment, Question, AssessmentAttempt, Answer


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "course",
        "assessment_type",
        "is_published",
        "created_at",
    )

    list_filter = (
        "assessment_type",
        "is_published",
    )

    search_fields = (
        "title",
        "course__title",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "assessment",
        "question_type",
        "position",
        "marks",
    )

    list_filter = (
        "question_type",
    )

    search_fields = (
        "question_text",
        "assessment__title",
    )


@admin.register(AssessmentAttempt)
class AssessmentAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "assessment",
        "student",
        "attempt_number",
        "status",
        "score",
        "total_marks",
    )

    list_filter = (
        "status",
    )

    search_fields = (
        "student__username",
        "assessment__title",
    )

    readonly_fields = (
        "started_at",
        "submitted_at",
        "graded_at",
    )


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "attempt",
        "question",
        "is_correct",
        "marks_awarded",
    )

    list_filter = (
        "is_correct",
    )

    search_fields = (
        "attempt__student__username",
        "question__question_text",
    )

    readonly_fields = (
        "answered_at",
    )