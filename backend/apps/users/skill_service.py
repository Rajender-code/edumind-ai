
from collections import defaultdict

from django.db.models import Count, Sum, Case, When, IntegerField
from django.utils import timezone

from apps.users.models import StudentSkill
from apps.assessments.models import Answer
from apps.ai_tutor.models import AIPracticeQuiz


def recalculate_student_skill_progress(student, skill_name=None):
    """
    Recalculate student skill proficiency using both:
    1. Objectively graded assessment answers.
    2. Completed and graded AI practice quizzes.

    This prevents either quiz system from overwriting the
    progress recorded by the other.
    """

    skill_totals = defaultdict(
        lambda: {
            "attempted": 0,
            "correct": 0,
        }
    )

    # ------------------------------------------
    # 1. Collect normal assessment results
    # ------------------------------------------

    assessment_results = (
        Answer.objects.filter(
            attempt__student=student,
            attempt__status="graded",
            question__skill_name__gt="",
            is_correct__isnull=False,
        )
        .values("question__skill_name")
        .annotate(
            attempted=Count("id"),
            correct=Sum(
                Case(
                    When(is_correct=True, then=1),
                    default=0,
                    output_field=IntegerField(),
                )
            ),
        )
    )

    for result in assessment_results:
        name = result["question__skill_name"]

        skill_totals[name]["attempted"] += result["attempted"]
        skill_totals[name]["correct"] += result["correct"] or 0

    # ------------------------------------------
    # 2. Collect graded AI practice quiz results
    # ------------------------------------------

    ai_quiz_results = (
        AIPracticeQuiz.objects.filter(
            user=student,
            status="graded",
            skill_name__gt="",
        )
        .values("skill_name")
        .annotate(
            attempted=Sum("total_questions"),
            correct=Sum("score"),
        )
    )

    for result in ai_quiz_results:
        name = result["skill_name"]

        skill_totals[name]["attempted"] += (
            result["attempted"] or 0
        )

        skill_totals[name]["correct"] += (
            result["correct"] or 0
        )

    # ------------------------------------------
    # 3. Recalculate and save combined progress
    # ------------------------------------------

    updated_skills = {}

    for name, totals in skill_totals.items():

        attempted = totals["attempted"]
        correct = totals["correct"]

        if attempted <= 0:
            continue

        proficiency = round(
            (correct / attempted) * 100
        )

        skill, _ = StudentSkill.objects.update_or_create(
            user=student,
            skill_name=name,
            defaults={
                "questions_attempted": attempted,
                "correct_answers": correct,
                "proficiency_score": proficiency,
                "last_assessed_at": timezone.now(),
            },
        )

        updated_skills[name] = skill

    # Return the requested skill when provided.
    if skill_name:
        for name, skill in updated_skills.items():
            if name.casefold() == skill_name.casefold():
                return skill

        return None

    return updated_skills
