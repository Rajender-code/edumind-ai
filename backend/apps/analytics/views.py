
from decimal import Decimal

from django.contrib.auth import get_user_model

from drf_spectacular.utils import extend_schema

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.users.permissions import IsAdmin, IsInstructor, IsStudent
from apps.courses.models import Course
from apps.users.models import UserProfile
from apps.enrollments.models import Enrollment
from apps.assessments.models import Assessment, AssessmentAttempt
from apps.lessons.models import Lesson, LessonProgress

from .serializers import (
    DashboardStatisticsSerializer,
    InstructorDashboardSerializer,
    StudentDashboardSerializer,
    StudentLearningInsightsSerializer,
)


class AdminDashboardAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(
        responses={200: DashboardStatisticsSerializer},
        description="Retrieve platform-wide administrator dashboard statistics.",
    )
    def get(self, request):
        User = get_user_model()

        # 1. User statistics
        total_users = User.objects.count()

        total_students = UserProfile.objects.filter(
            role="student"
        ).count()

        total_instructors = UserProfile.objects.filter(
            role="instructor"
        ).count()

        # 2. Course statistics
        total_courses = Course.objects.count()

        published_courses = Course.objects.filter(
            is_published=True
        ).count()

        # 3. Enrollment statistics
        enrollments = Enrollment.objects.select_related(
            "course", "student"
        )

        total_enrollments = enrollments.count()

        completed_enrollments = enrollments.filter(
            status="completed"
        ).count()

        if total_enrollments > 0:
            enrollment_completion_percentage = round(
                (completed_enrollments / total_enrollments) * 100,
                2,
            )
        else:
            enrollment_completion_percentage = 0.0

        # 4. Assessment statistics
        total_assessments = Assessment.objects.count()

        total_assessment_attempts = AssessmentAttempt.objects.count()

        # 5. Lesson statistics
        total_lessons = Lesson.objects.filter(
            is_published=True
        ).count()

        completed_lesson_records = 0
        total_possible_completions = 0

        for enrollment in enrollments.filter(
            status__in=["active", "completed"]
        ):
            course_lessons = Lesson.objects.filter(
                course=enrollment.course,
                is_published=True,
            )

            course_lesson_count = course_lessons.count()

            total_possible_completions += course_lesson_count

            completed_lesson_records += LessonProgress.objects.filter(
                student=enrollment.student,
                lesson__in=course_lessons,
                is_completed=True,
            ).count()

        if total_possible_completions > 0:
            lesson_completion_percentage = round(
                (
                    completed_lesson_records
                    / total_possible_completions
                ) * 100,
                2,
            )
        else:
            lesson_completion_percentage = 0.0

        # 6. Build API response
        data = {
            "total_users": total_users,
            "total_students": total_students,
            "total_instructors": total_instructors,
            "total_courses": total_courses,
            "published_courses": published_courses,
            "total_enrollments": total_enrollments,
            "completed_enrollments": completed_enrollments,
            "enrollment_completion_percentage":
                enrollment_completion_percentage,
            "total_assessments": total_assessments,
            "total_assessment_attempts":
                total_assessment_attempts,
            "total_lessons": total_lessons,
            "completed_lesson_records":
                completed_lesson_records,
            "lesson_completion_percentage":
                lesson_completion_percentage,
        }

        serializer = DashboardStatisticsSerializer(data)

        return Response(serializer.data)


class InstructorDashboardAPIView(APIView):
    permission_classes = [IsAuthenticated, IsInstructor]

    @extend_schema(
        responses={200: InstructorDashboardSerializer},
        description="Retrieve dashboard statistics for the instructor.",
    )
    def get(self, request):
        courses = Course.objects.filter(
            instructor=request.user
        )

        course_analytics = []

        for course in courses:
            # Students enrolled in this course
            enrollments = Enrollment.objects.filter(
                course=course
            )

            enrolled_student_ids = enrollments.values_list(
                "student_id",
                flat=True,
            ).distinct()

            # Published lessons in this course
            total_lessons = Lesson.objects.filter(
                course=course,
                is_published=True,
            ).count()

            # Completed lessons by enrolled students
            completed_lessons = LessonProgress.objects.filter(
                student_id__in=enrolled_student_ids,
                lesson__course=course,
                lesson__is_published=True,
                is_completed=True,
            ).count()

            # Calculate course completion percentage
            possible_completions = (
                total_lessons * len(set(enrolled_student_ids))
            )

            if possible_completions > 0:
                completion_percentage = round(
                    (completed_lessons / possible_completions) * 100,
                    2,
                )
            else:
                completion_percentage = 0.0

            course_analytics.append({
                "course_id": course.id,
                "course_title": course.title,
                "total_enrollments": enrollments.count(),
                "total_lessons": total_lessons,
                "completed_lessons": completed_lessons,
                "lesson_completion_percentage": completion_percentage,
            })

        data = {
            "total_courses": courses.count(),
            "published_courses": courses.filter(
                is_published=True
            ).count(),
            "total_enrollments": Enrollment.objects.filter(
                course__instructor=request.user
            ).count(),
            "total_assessments": Assessment.objects.filter(
                created_by=request.user
            ).count(),
            "courses": course_analytics,
        }

        serializer = InstructorDashboardSerializer(data)

        return Response(serializer.data)


class StudentDashboardAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudent]

    @extend_schema(
        responses={200: StudentDashboardSerializer},
        description="Retrieve the authenticated student's dashboard.",
    )
    def get(self, request):
        enrollments = Enrollment.objects.filter(
            student=request.user
        )

        attempts = AssessmentAttempt.objects.filter(
            student=request.user,
            status="graded",
        ).select_related("assessment")

        passed_count = 0

        for attempt in attempts:
            if attempt.total_marks is None or not attempt.total_marks:
                continue

            if attempt.score is None:
                continue

            required_score = (
                Decimal(str(attempt.total_marks))
                * Decimal(str(attempt.assessment.pass_percentage))
                / Decimal("100")
            )

            if Decimal(str(attempt.score)) >= required_score:
                passed_count += 1

        # Get courses in which this student is enrolled
        enrolled_course_ids = enrollments.values_list(
            "course_id",
            flat=True,
        )

        # Count published lessons in enrolled courses
        total_lessons = Lesson.objects.filter(
            course_id__in=enrolled_course_ids,
            is_published=True,
        ).count()

        # Count completed lessons for this student
        completed_lessons = LessonProgress.objects.filter(
            student=request.user,
            lesson__course_id__in=enrolled_course_ids,
            lesson__is_published=True,
            is_completed=True,
        ).count()

        # Calculate lesson completion percentage
        if total_lessons > 0:
            lesson_completion_percentage = round(
                (completed_lessons / total_lessons) * 100,
                2,
            )
        else:
            lesson_completion_percentage = 0.0

        data = {
            "total_enrollments": enrollments.count(),
            "active_enrollments": enrollments.filter(
                status="active"
            ).count(),
            "completed_enrollments": enrollments.filter(
                status="completed"
            ).count(),
            "total_assessment_attempts": AssessmentAttempt.objects.filter(
                student=request.user
            ).count(),
            "passed_assessments": passed_count,
            "total_lessons": total_lessons,
            "completed_lessons": completed_lessons,
            "lesson_completion_percentage": lesson_completion_percentage,
        }

        serializer = StudentDashboardSerializer(data)

        return Response(serializer.data)


class StudentLearningInsightsAPIView(APIView):
    permission_classes = [IsAuthenticated, IsStudent]

    @extend_schema(
        responses={200: StudentLearningInsightsSerializer},
        description="Retrieve personalized learning insights for the student.",
    )
    def get(self, request):

        # 1. Get active enrollments
        active_enrollments = Enrollment.objects.filter(
            student=request.user,
            status="active",
        ).select_related("course")

        active_course_ids = list(
            active_enrollments.values_list(
                "course_id",
                flat=True,
            )
        )

        # 2. Get published lessons
        lessons = Lesson.objects.filter(
            course_id__in=active_course_ids,
            is_published=True,
        ).order_by("course_id", "position")

        total_lessons = lessons.count()

        # 3. Get completed lessons
        completed_lesson_ids = set(
            LessonProgress.objects.filter(
                student=request.user,
                lesson__course_id__in=active_course_ids,
                is_completed=True,
            ).values_list("lesson_id", flat=True)
        )

        completed_lessons = len(
            completed_lesson_ids.intersection(
                set(lessons.values_list("id", flat=True))
            )
        )

        # 4. Calculate lesson completion percentage
        if total_lessons > 0:
            completion_percentage = round(
                (completed_lessons / total_lessons) * 100,
                2,
            )
        else:
            completion_percentage = 0.0

        # 5. Get graded assessment attempts
        attempts = AssessmentAttempt.objects.filter(
            student=request.user,
            status="graded",
        ).select_related("assessment").order_by("-id")

        graded_assessments = attempts.count()
        passed_assessments = 0
        weak_assessment_count = 0

        for attempt in attempts:

            if attempt.total_marks is None or attempt.score is None:
                continue

            total_marks = Decimal(str(attempt.total_marks))

            if total_marks <= 0:
                continue

            score = Decimal(str(attempt.score))

            percentage = (
                score / total_marks
            ) * Decimal("100")

            required_percentage = Decimal(
                str(attempt.assessment.pass_percentage)
            )

            if percentage >= required_percentage:
                passed_assessments += 1
            else:
                weak_assessment_count += 1

        # 6. Generate personalized insights
        insights = []

        if not active_course_ids:

            insights.append({
                "category": "enrollment",
                "title": "Start your learning journey",
                "message": (
                    "You currently have no active course enrollments. "
                    "Explore available courses and enroll in one to begin."
                ),
                "priority": "high",
            })

        elif total_lessons == 0:

            insights.append({
                "category": "learning",
                "title": "Lessons not available yet",
                "message": (
                    "Your active courses do not currently have "
                    "published lessons available."
                ),
                "priority": "medium",
            })

        elif completed_lessons == 0:

            insights.append({
                "category": "learning",
                "title": "Begin your first lesson",
                "message": (
                    "You have not completed any lessons yet. "
                    "Start with an available lesson in your enrolled courses."
                ),
                "priority": "high",
            })

        elif completed_lessons < total_lessons:

            remaining_lessons = total_lessons - completed_lessons

            insights.append({
                "category": "learning",
                "title": "Continue your learning progress",
                "message": (
                    f"You have completed {completed_lessons} of "
                    f"{total_lessons} lessons. "
                    f"{remaining_lessons} lessons remain. "
                    "Continue studying to improve your completion rate."
                ),
                "priority": "medium",
            })

        else:

            insights.append({
                "category": "learning",
                "title": "Excellent learning progress",
                "message": (
                    "You have completed all published lessons "
                    "in your active enrolled courses."
                ),
                "priority": "low",
            })

        # 7. Assessment insights
        if graded_assessments == 0:

            insights.append({
                "category": "assessment",
                "title": "Attempt your first assessment",
                "message": (
                    "You do not have any graded assessment attempts yet. "
                    "Try an available quiz to evaluate your knowledge."
                ),
                "priority": "medium",
            })

        elif weak_assessment_count > 0:

            insights.append({
                "category": "assessment",
                "title": "Improve assessment performance",
                "message": (
                    f"You have {weak_assessment_count} graded attempts "
                    "below their required passing percentage. "
                    "Review the relevant course material and practice again."
                ),
                "priority": "high",
            })

        else:

            insights.append({
                "category": "assessment",
                "title": "Good assessment performance",
                "message": (
                    "All your graded assessment attempts "
                    "have met their passing requirements."
                ),
                "priority": "low",
            })

        # 8. Build API response
        data = {
            "total_active_courses": len(active_course_ids),
            "total_lessons": total_lessons,
            "completed_lessons": completed_lessons,
            "lesson_completion_percentage": completion_percentage,
            "graded_assessments": graded_assessments,
            "passed_assessments": passed_assessments,
            "insights": insights,
        }

        serializer = StudentLearningInsightsSerializer(data)

        return Response(serializer.data)
