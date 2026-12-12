
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsStudent(BasePermission):
    message = "Student access only."

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        profile = getattr(user, "profile", None)

        return profile is not None and profile.role == "student"


class IsInstructor(BasePermission):
    message = "Instructor access only."

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        profile = getattr(user, "profile", None)

        return profile is not None and profile.role == "instructor"


class IsAdmin(BasePermission):
    message = "Administrator access only."

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        profile = getattr(user, "profile", None)

        return profile is not None and profile.role == "admin"


class IsInstructorOrAdmin(BasePermission):
    message = "Instructor or administrator access required."

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        profile = getattr(user, "profile", None)

        return (
            profile is not None
            and profile.role in ["instructor", "admin"]
        )


class IsOwnerOrAdmin(BasePermission):
    message = "You can only access your own object."

    def has_object_permission(self, request, view, obj):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        profile = getattr(user, "profile", None)

        if profile and profile.role == "admin":
            return True

        owner = getattr(obj, "user", None)

        if owner is None:
            owner = getattr(obj, "student", None)

        return owner == user
