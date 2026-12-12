
from rest_framework import serializers


# ==========================================
# ADMIN DASHBOARD SERIALIZER
# ==========================================

class DashboardStatisticsSerializer(serializers.Serializer):

    # User statistics
    total_users = serializers.IntegerField()
    total_students = serializers.IntegerField()
    total_instructors = serializers.IntegerField()

    # Course statistics
    total_courses = serializers.IntegerField()
    published_courses = serializers.IntegerField()

    # Enrollment statistics
    total_enrollments = serializers.IntegerField()
    completed_enrollments = serializers.IntegerField()
    enrollment_completion_percentage = serializers.FloatField()

    # Assessment statistics
    total_assessments = serializers.IntegerField()
    total_assessment_attempts = serializers.IntegerField()

    # Lesson statistics
    total_lessons = serializers.IntegerField()
    completed_lesson_records = serializers.IntegerField()
    lesson_completion_percentage = serializers.FloatField()


# ==========================================
# INSTRUCTOR COURSE ANALYTICS SERIALIZER
# ==========================================

class InstructorCourseAnalyticsSerializer(serializers.Serializer):

    course_id = serializers.IntegerField()
    course_title = serializers.CharField()

    total_enrollments = serializers.IntegerField()

    total_lessons = serializers.IntegerField()
    completed_lessons = serializers.IntegerField()

    lesson_completion_percentage = serializers.FloatField()


# ==========================================
# INSTRUCTOR DASHBOARD SERIALIZER
# ==========================================

class InstructorDashboardSerializer(serializers.Serializer):

    total_courses = serializers.IntegerField()
    published_courses = serializers.IntegerField()
    total_enrollments = serializers.IntegerField()
    total_assessments = serializers.IntegerField()

    courses = InstructorCourseAnalyticsSerializer(many=True)


# ==========================================
# STUDENT DASHBOARD SERIALIZER
# ==========================================

class StudentDashboardSerializer(serializers.Serializer):

    # Enrollment statistics
    total_enrollments = serializers.IntegerField()
    active_enrollments = serializers.IntegerField()
    completed_enrollments = serializers.IntegerField()

    # Assessment statistics
    total_assessment_attempts = serializers.IntegerField()
    passed_assessments = serializers.IntegerField()

    # Lesson learning progress
    total_lessons = serializers.IntegerField()
    completed_lessons = serializers.IntegerField()
    lesson_completion_percentage = serializers.FloatField()
# ==========================================
# STUDENT LEARNING INSIGHTS SERIALIZERS
# ==========================================

class LearningInsightItemSerializer(serializers.Serializer):
    category = serializers.CharField()
    title = serializers.CharField()
    message = serializers.CharField()
    priority = serializers.CharField()


class StudentLearningInsightsSerializer(serializers.Serializer):
    total_active_courses = serializers.IntegerField()
    total_lessons = serializers.IntegerField()
    completed_lessons = serializers.IntegerField()
    lesson_completion_percentage = serializers.FloatField()

    graded_assessments = serializers.IntegerField()
    passed_assessments = serializers.IntegerField()

    insights = LearningInsightItemSerializer(many=True)