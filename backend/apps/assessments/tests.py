from django.test import TestCase
from django.contrib.auth import get_user_model

from rest_framework.test import APIClient

from apps.courses.models import Course
from apps.users.models import StudentSkill, UserProfile

from .models import (
    Assessment,
    Question,
    AssessmentAttempt,
    Answer,
)

from .views import update_student_skill_progress


User = get_user_model()


# ============================================================
# STUDENT SKILL PROGRESS TESTS
# ============================================================

class StudentSkillProgressTests(TestCase):

    def setUp(self):
        self.instructor = User.objects.create_user(
            username="test_instructor",
            password="TestPassword123!"
        )

        self.student = User.objects.create_user(
            username="test_student",
            password="TestPassword123!"
        )

        self.other_student = User.objects.create_user(
            username="other_student",
            password="TestPassword123!"
        )

        self.course = Course.objects.create(
            title="Python Testing Course",
            slug="python-testing-course",
            description="Course for testing skill tracking.",
            instructor=self.instructor,
            category="Programming",
            difficulty="beginner",
            price=0,
            is_published=True,
        )

        self.assessment = Assessment.objects.create(
            course=self.course,
            created_by=self.instructor,
            title="Python Fundamentals Quiz",
            assessment_type="quiz",
            time_limit_minutes=30,
            max_attempts=3,
            pass_percentage=60,
            is_published=True,
        )

    def create_attempt_with_answers(
        self,
        student,
        results,
        status="graded",
        attempt_number=1,
        skill_name="Python Functions",
    ):
        """
        Create an assessment attempt and its answers.

        True means correct.
        False means incorrect.

        Questions are reused for the same assessment
        and position to prevent duplicate positions.
        """

        attempt = AssessmentAttempt.objects.create(
            assessment=self.assessment,
            student=student,
            attempt_number=attempt_number,
            status=status,
        )

        for index, is_correct in enumerate(results):

            question, created = Question.objects.update_or_create(
                assessment=self.assessment,
                position=index + 1,
                defaults={
                    "question_text": f"Test question {index + 1}",
                    "question_type": "multiple_choice",
                    "skill_name": skill_name,
                    "options": ["A", "B", "C", "D"],
                    "correct_answer": {"answer": "A"},
                    "explanation": "Test explanation",
                    "marks": 1,
                },
            )

            Answer.objects.create(
                attempt=attempt,
                question=question,
                answer_text="A",
                selected_options=["A"],
                is_correct=is_correct,
                marks_awarded=1 if is_correct else 0,
            )

        return attempt

    def test_eight_correct_answers_produce_80_percent(self):

        self.create_attempt_with_answers(
            student=self.student,
            results=[
                True, True, True, True,
                True, True, True, True,
                False, False,
            ],
        )

        update_student_skill_progress(self.student)

        skill = StudentSkill.objects.get(
            user=self.student,
            skill_name="Python Functions",
        )

        self.assertEqual(skill.questions_attempted, 10)
        self.assertEqual(skill.correct_answers, 8)
        self.assertEqual(skill.proficiency_score, 80)
        self.assertEqual(skill.status, "proficient")

    def test_incorrect_answers_are_counted_as_attempted(self):

        self.create_attempt_with_answers(
            student=self.student,
            results=[True, False, False, True],
        )

        update_student_skill_progress(self.student)

        skill = StudentSkill.objects.get(
            user=self.student,
            skill_name="Python Functions",
        )

        self.assertEqual(skill.questions_attempted, 4)
        self.assertEqual(skill.correct_answers, 2)
        self.assertEqual(skill.proficiency_score, 50)

    def test_multiple_graded_attempts_are_aggregated(self):

        self.create_attempt_with_answers(
            student=self.student,
            results=[True, False],
            attempt_number=1,
        )

        self.create_attempt_with_answers(
            student=self.student,
            results=[True, False],
            attempt_number=2,
        )

        update_student_skill_progress(self.student)

        skill = StudentSkill.objects.get(
            user=self.student,
            skill_name="Python Functions",
        )

        self.assertEqual(skill.questions_attempted, 4)
        self.assertEqual(skill.correct_answers, 2)
        self.assertEqual(skill.proficiency_score, 50)

    def test_submitted_but_ungraded_attempt_is_excluded(self):

        self.create_attempt_with_answers(
            student=self.student,
            results=[True, True, True],
            status="submitted",
        )

        update_student_skill_progress(self.student)

        self.assertFalse(
            StudentSkill.objects.filter(
                user=self.student,
                skill_name="Python Functions",
            ).exists()
        )

    def test_existing_skill_record_is_updated_without_duplication(self):

        existing_skill = StudentSkill.objects.create(
            user=self.student,
            skill_name="Python Functions",
            proficiency_score=20,
            questions_attempted=1,
            correct_answers=0,
        )

        self.create_attempt_with_answers(
            student=self.student,
            results=[True, True, False, True],
        )

        update_student_skill_progress(self.student)

        existing_skill.refresh_from_db()

        self.assertEqual(existing_skill.questions_attempted, 4)
        self.assertEqual(existing_skill.correct_answers, 3)
        self.assertEqual(existing_skill.proficiency_score, 75)

        self.assertEqual(
            StudentSkill.objects.filter(
                user=self.student,
                skill_name="Python Functions",
            ).count(),
            1,
        )

    def test_skill_records_are_separated_between_students(self):

        self.create_attempt_with_answers(
            student=self.student,
            results=[True, True, False, False],
        )

        self.create_attempt_with_answers(
            student=self.other_student,
            results=[True, True, True, True],
        )

        update_student_skill_progress(self.student)
        update_student_skill_progress(self.other_student)

        student_skill = StudentSkill.objects.get(
            user=self.student,
            skill_name="Python Functions",
        )

        other_skill = StudentSkill.objects.get(
            user=self.other_student,
            skill_name="Python Functions",
        )

        self.assertEqual(student_skill.proficiency_score, 50)
        self.assertEqual(other_skill.proficiency_score, 100)

        self.assertEqual(
            StudentSkill.objects.filter(
                skill_name="Python Functions"
            ).count(),
            2,
        )


# ============================================================
# MANUAL GRADING API TESTS
# ============================================================

class ManualGradingAPITests(TestCase):

    def setUp(self):

        self.client = APIClient()

        # Create users.
        self.instructor = User.objects.create_user(
            username="grading_instructor",
            password="TestPassword123!"
        )

        self.other_instructor = User.objects.create_user(
            username="other_grading_instructor",
            password="TestPassword123!"
        )

        self.student = User.objects.create_user(
            username="grading_student",
            password="TestPassword123!"
        )

        self.admin = User.objects.create_user(
            username="grading_admin",
            password="TestPassword123!"
        )

        # Ensure each user has the correct profile role.
        UserProfile.objects.update_or_create(
            user=self.instructor,
            defaults={"role": "instructor"},
        )

        UserProfile.objects.update_or_create(
            user=self.other_instructor,
            defaults={"role": "instructor"},
        )

        UserProfile.objects.update_or_create(
            user=self.student,
            defaults={"role": "student"},
        )

        UserProfile.objects.update_or_create(
            user=self.admin,
            defaults={"role": "admin"},
        )

        # Create course.
        self.course = Course.objects.create(
            title="Manual Grading Test Course",
            slug="manual-grading-test-course",
            description="Course for manual grading API tests.",
            instructor=self.instructor,
            category="Programming",
            difficulty="beginner",
            price=0,
            is_published=True,
        )

        # Create assessment.
        self.assessment = Assessment.objects.create(
            course=self.course,
            created_by=self.instructor,
            title="Manual Grading Test Assessment",
            assessment_type="quiz",
            time_limit_minutes=30,
            max_attempts=5,
            pass_percentage=60,
            is_published=True,
        )

        # Create first written question.
        self.question = Question.objects.create(
            assessment=self.assessment,
            question_text="Explain what a Python function is.",
            skill_name="Python Functions",
            question_type="short_answer",
            options=[],
            correct_answer={},
            explanation="A function is a reusable block of code.",
            marks=5,
            position=1,
        )

        # Create a submitted attempt.
        self.attempt = AssessmentAttempt.objects.create(
            assessment=self.assessment,
            student=self.student,
            attempt_number=1,
            status="submitted",
        )

        # Create an ungraded written answer.
        self.answer = Answer.objects.create(
            attempt=self.attempt,
            question=self.question,
            answer_text=(
                "A Python function is a reusable block of code "
                "that performs a specific task."
            ),
            selected_options=[],
            is_correct=None,
            marks_awarded=0,
            instructor_feedback="",
        )

        self.manual_grade_url = (
            f"/api/v1/assessments/attempts/"
            f"{self.attempt.id}/manual-grade/"
        )

    def grade_answer(
        self,
        answer,
        marks_awarded=4,
        feedback="Good explanation.",
    ):

        return self.client.post(
            self.manual_grade_url,
            {
                "answer_id": answer.id,
                "marks_awarded": marks_awarded,
                "instructor_feedback": feedback,
            },
            format="json",
        )

    def test_instructor_can_manually_grade_written_answer(self):

        self.client.force_authenticate(
            user=self.instructor
        )

        response = self.grade_answer(
            self.answer,
            marks_awarded=4,
            feedback="Good explanation.",
        )

        self.assertEqual(response.status_code, 200)

        self.answer.refresh_from_db()
        self.attempt.refresh_from_db()

        self.assertEqual(self.answer.marks_awarded, 4)
        self.assertEqual(
            self.answer.instructor_feedback,
            "Good explanation.",
        )

        self.assertFalse(self.answer.is_correct)

        self.assertEqual(self.attempt.score, 4)
        self.assertEqual(self.attempt.status, "graded")
        self.assertIsNotNone(self.attempt.graded_at)

    def test_attempt_remains_submitted_while_other_written_answers_are_pending(self):

        second_question = Question.objects.create(
            assessment=self.assessment,
            question_text="Why are functions useful?",
            skill_name="Python Functions",
            question_type="essay",
            options=[],
            correct_answer={},
            explanation="Functions improve code reuse.",
            marks=5,
            position=2,
        )

        second_answer = Answer.objects.create(
            attempt=self.attempt,
            question=second_question,
            answer_text="Functions help organize reusable code.",
            selected_options=[],
            is_correct=None,
            marks_awarded=0,
            instructor_feedback="",
        )

        self.client.force_authenticate(
            user=self.instructor
        )

        first_response = self.grade_answer(
            self.answer,
            marks_awarded=4,
        )

        self.assertEqual(first_response.status_code, 200)

        self.attempt.refresh_from_db()

        self.assertEqual(self.attempt.status, "submitted")
        self.assertEqual(self.attempt.score, 4)

        second_response = self.grade_answer(
            second_answer,
            marks_awarded=5,
            feedback="Excellent answer.",
        )

        self.assertEqual(second_response.status_code, 200)

        self.attempt.refresh_from_db()
        second_answer.refresh_from_db()

        self.assertEqual(self.attempt.status, "graded")
        self.assertEqual(self.attempt.score, 9)
        self.assertIsNotNone(self.attempt.graded_at)

        self.assertEqual(
            second_answer.instructor_feedback,
            "Excellent answer.",
        )

    def test_other_instructor_cannot_grade_assessment(self):

        self.client.force_authenticate(
            user=self.other_instructor
        )

        response = self.grade_answer(self.answer)

        self.assertEqual(response.status_code, 403)

        self.answer.refresh_from_db()
        self.attempt.refresh_from_db()

        self.assertIsNone(self.answer.is_correct)
        self.assertEqual(self.attempt.status, "submitted")

    def test_student_cannot_manually_grade_answer(self):

        self.client.force_authenticate(
            user=self.student
        )

        response = self.grade_answer(self.answer)

        self.assertEqual(response.status_code, 403)

        self.answer.refresh_from_db()

        self.assertIsNone(self.answer.is_correct)

    def test_marks_cannot_exceed_question_maximum(self):

        self.client.force_authenticate(
            user=self.instructor
        )

        response = self.grade_answer(
            self.answer,
            marks_awarded=6,
        )

        self.assertEqual(response.status_code, 400)

        self.answer.refresh_from_db()
        self.attempt.refresh_from_db()

        self.assertEqual(self.answer.marks_awarded, 0)
        self.assertIsNone(self.answer.is_correct)
        self.assertEqual(self.attempt.status, "submitted")

    def test_already_graded_attempt_cannot_be_graded_again(self):

        self.attempt.status = "graded"
        self.attempt.save(update_fields=["status"])

        self.client.force_authenticate(
            user=self.instructor
        )

        response = self.grade_answer(self.answer)

        self.assertEqual(response.status_code, 400)

        self.answer.refresh_from_db()

        self.assertIsNone(self.answer.is_correct)

    def test_admin_can_manually_grade_written_answer(self):

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.grade_answer(
            self.answer,
            marks_awarded=5,
            feedback="Excellent answer.",
        )

        self.assertEqual(response.status_code, 200)

        self.answer.refresh_from_db()
        self.attempt.refresh_from_db()

        self.assertEqual(self.answer.marks_awarded, 5)
        self.assertTrue(self.answer.is_correct)
        self.assertEqual(self.attempt.status, "graded")
        self.assertEqual(self.attempt.score, 5)