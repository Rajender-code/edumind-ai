
from rest_framework.permissions import BasePermission


class IsCourseInstructorOrAdmin(BasePermission):

    message = "You can only manage your own courses."

    def has_object_permission(self, request, view, obj):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        # Django superuser has full access
        if user.is_superuser:
            return True

        profile = getattr(user, "profile", None)

        if profile is None:
            return False

        # Platform administrator
        if profile.role == "admin":
            return True

        # Instructor can manage only their own course
        if profile.role == "instructor":
            return obj.instructor_id == user.id

        return False



from rest_framework.permissions import BasePermission


class IsPublishedCourseOrInstructor(BasePermission):
    """
    Published courses can be viewed publicly.
    Instructors can view their own unpublished courses.
    Admins can view all courses.
    """

    def has_object_permission(self, request, view, obj):
        user = request.user

        if obj.is_published:
            return True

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
            return obj.instructor_id == user.id

        return False
