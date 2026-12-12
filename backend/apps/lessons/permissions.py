
from rest_framework.permissions import BasePermission


class IsLessonInstructorOrAdmin(BasePermission):

    message = "You can only manage lessons in your own courses."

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
            return obj.course.instructor_id == user.id

        return False
