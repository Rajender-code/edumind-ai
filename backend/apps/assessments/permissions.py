from rest_framework.permissions import BasePermission


class IsAssessmentInstructorOrAdmin(BasePermission):

    message = "You can only manage your own assessments."

    def has_object_permission(self, request, view, obj):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        profile = getattr(user, "profile", None)

        if profile is None:
            return False

        if profile.role == "admin":
            return True

        if profile.role == "instructor":
            return obj.created_by_id == user.id

        return False

class IsQuestionInstructorOrAdmin(BasePermission):

    message = "You can only manage questions for your own assessments."

    def has_object_permission(self, request, view, obj):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        profile = getattr(user, "profile", None)

        if profile is None:
            return False

        if profile.role == "admin":
            return True

        if profile.role == "instructor":
            return obj.assessment.created_by_id == user.id

        return False