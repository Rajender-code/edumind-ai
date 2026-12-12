
# ============================
# apps/users/recommendation_service.py
# ============================

import re

from apps.courses.models import Course
from apps.lessons.models import LessonProgress

from .models import StudentSkill, StudentLearningGoal


# ============================
# SKILL-SPECIFIC TOPIC MAPPINGS
# ============================

SKILL_TOPIC_MAP = {
    "python functions": [
        "function",
        "functions",
        "def",
        "arguments",
        "parameters",
        "return",
    ],

    "python fundamentals": [
        "introduction",
        "variables",
        "data types",
        "syntax",
        "operators",
        "keywords",
        "basics",
        "fundamentals",
    ],

    "python": [
        "introduction",
        "variables",
        "data types",
        "functions",
        "syntax",
        "operators",
        "basics",
    ],
}


# ============================
# TEXT NORMALIZATION
# ============================

def normalize_text(value):
    """Normalize text for reliable keyword matching."""

    if not value:
        return ""

    return re.sub(
        r"[^a-z0-9\s]",
        " ",
        str(value).lower()
    ).strip()


# ============================
# SKILL TOPIC EXTRACTION
# ============================

def get_skill_topics(skill_name):
    """Return topics relevant to a student's skill."""

    normalized = normalize_text(skill_name)

    if normalized in SKILL_TOPIC_MAP:
        return SKILL_TOPIC_MAP[normalized]

    return [
        word
        for word in normalized.split()
        if len(word) > 2
    ]


# ============================
# LESSON RELEVANCE CALCULATION
# ============================

def calculate_lesson_relevance(lesson, topics):
    """Calculate relevance using lesson title and content."""

    title = normalize_text(lesson.title)
    content = normalize_text(lesson.content)

    score = 0
    matched_topics = []

    for topic in topics:

        normalized_topic = normalize_text(topic)

        if not normalized_topic:
            continue

        # Lesson title receives higher weight.
        if normalized_topic in title:
            score += 10
            matched_topics.append(topic)

        # Lesson content receives lower weight.
        elif normalized_topic in content:
            score += 3
            matched_topics.append(topic)

    return score, matched_topics


# ============================
# GOAL-BASED PRIORITY CALCULATION
# ============================

def calculate_goal_bonus(skill_name, goals):
    """
    Give recommendations additional priority
    when they match an active learning goal.
    """

    skill_words = set(
        normalize_text(skill_name).split()
    )

    priority_weights = {
        "low": 5,
        "medium": 10,
        "high": 20,
    }

    bonus = 0
    matched_goals = []

    for goal in goals:

        goal_text = normalize_text(
            " ".join([
                goal.title or "",
                goal.target_skill or "",
                goal.description or "",
            ])
        )

        goal_words = set(goal_text.split())

        matching_words = skill_words.intersection(
            goal_words
        )

        # Match the skill against the learning goal.
        if matching_words:

            bonus += priority_weights.get(
                goal.priority,
                0
            )

            matched_goals.append(goal.title)

    return bonus, matched_goals


# ============================
# PERSONALIZED RECOMMENDATION ENGINE
# ============================

def generate_learning_recommendations(student):
    """
    Generate personalized learning recommendations
    based on:

    1. Student skill levels
    2. Active learning goals
    3. Goal priorities
    4. Published courses
    5. Published lessons
    6. Lesson relevance
    7. Student lesson completion progress
    """

    # ============================
    # GET STUDENT SKILLS
    # ============================

    skills = StudentSkill.objects.filter(
        user=student
    ).order_by("proficiency_score")

    weak_skills = skills.filter(
        proficiency_score__lt=60
    )

    # ============================
    # GET ACTIVE LEARNING GOALS
    # ============================

    learning_goals = list(
        StudentLearningGoal.objects.filter(
            user=student,
            status="active"
        )
    )

    # ============================
    # GET PUBLISHED COURSES
    # ============================

    courses = Course.objects.filter(
        is_published=True
    ).prefetch_related(
        "lessons"
    ).order_by("title")

    # ============================
    # GET COMPLETED LESSON IDS
    # ============================

    completed_lesson_ids = set(
        LessonProgress.objects.filter(
            student=student,
            is_completed=True
        ).values_list(
            "lesson_id",
            flat=True
        )
    )

    recommendations = []

    # ============================
    # PROCESS EACH WEAK SKILL
    # ============================

    for skill in weak_skills:

        topics = get_skill_topics(
            skill.skill_name
        )

        if not topics:
            continue

        # ============================
        # CALCULATE GOAL PRIORITY
        # ============================

        goal_bonus, matched_goals = calculate_goal_bonus(
            skill.skill_name,
            learning_goals
        )

        for course in courses:

            matching_lessons = []

            # ============================
            # CHECK COURSE LESSONS
            # ============================

            for lesson in course.lessons.all():

                # Ignore unpublished lessons.
                if not lesson.is_published:
                    continue

                # Ignore already completed lessons.
                if lesson.id in completed_lesson_ids:
                    continue

                # Calculate lesson relevance.
                relevance_score, matched_topics = (
                    calculate_lesson_relevance(
                        lesson,
                        topics
                    )
                )

                if relevance_score > 0:

                    matching_lessons.append({
    "lesson_id": lesson.id,
    "lesson_slug": lesson.slug,
    "lesson_title": lesson.title,
    "position": lesson.position,
    "duration_minutes": lesson.duration_minutes,
    "relevance_score": relevance_score,
})

            # Skip courses without matching incomplete lessons.
            if not matching_lessons:
                continue

            # ============================
            # SORT LESSONS BY RELEVANCE
            # ============================

            matching_lessons.sort(
                key=lambda item: (
                    -item["relevance_score"],
                    item["position"]
                )
            )

            # Limit recommended lessons.
            matching_lessons = matching_lessons[:5]

            # ============================
            # CALCULATE RECOMMENDATION SCORE
            # ============================

            recommendation_score = sum(
                lesson["relevance_score"]
                for lesson in matching_lessons
            )

            # Give weaker skills higher priority.
            recommendation_score += (
                100 - skill.proficiency_score
            )

            # Add matching learning goal priority.
            recommendation_score += goal_bonus

            # ============================
            # BUILD RECOMMENDATION REASON
            # ============================

            reason = (
                f"Recommended to improve {skill.skill_name}."
            )

            if matched_goals:
                reason += (
                    " Matches your learning goal: "
                    + ", ".join(matched_goals)
                    + "."
                )

            # ============================
            # BUILD RECOMMENDATION
            # ============================

            recommendations.append({

                "skill_name": skill.skill_name,

                "proficiency_score": skill.proficiency_score,

                "skill_status": skill.status,

                "course_id": course.id,

                "course_title": course.title,

                "course_category": course.category,

                "course_difficulty": course.difficulty,

                "recommendation_score": recommendation_score,

                "goal_priority_bonus": goal_bonus,

                "matched_goals": matched_goals,

                "reason": reason,

                "recommended_lessons": matching_lessons,

            })

    # ============================
    # SORT RECOMMENDATIONS
    # ============================

    recommendations.sort(
        key=lambda item: item["recommendation_score"],
        reverse=True
    )

    # ============================
    # RETURN FINAL RESPONSE
    # ============================

    return {

        "student_id": student.id,

        "weak_skills": [
            {
                "skill_name": skill.skill_name,
                "proficiency_score": skill.proficiency_score,
                "status": skill.status,
            }
            for skill in weak_skills
        ],

        "active_learning_goals": [
            {
                "id": goal.id,
                "title": goal.title,
                "target_skill": goal.target_skill,
                "priority": goal.priority,
            }
            for goal in learning_goals
        ],

        "recommendations": recommendations[:10],

        "total_recommendations": min(
            len(recommendations),
            10
        ),
    }



# ============================
# ADAPTIVE LEARNING PATH ENGINE
# ============================

def generate_adaptive_learning_path(student):
    """
    Build an ordered learning path using:
    1. Existing personalized recommendations
    2. Course lesson sequence
    3. Completed lesson progress

    Completed lessons remain visible.
    The first incomplete lesson becomes current.
    Remaining incomplete lessons become upcoming.
    """

    from apps.lessons.models import Lesson

    # Reuse the existing recommendation engine.
    recommendation_data = generate_learning_recommendations(
        student
    )

    recommendations = recommendation_data.get(
        "recommendations",
        []
    )

    # Group recommendations by course.
    course_paths = {}

    for recommendation in recommendations:

        course_id = recommendation["course_id"]

        if course_id not in course_paths:

            course_paths[course_id] = {
                "course_id": course_id,
                "course_title": recommendation["course_title"],
                "course_category": recommendation["course_category"],
                "course_difficulty": recommendation["course_difficulty"],
                "recommendation_score": recommendation[
                    "recommendation_score"
                ],
                "target_position": 0,
                "matched_skills": set(),
                "lesson_matches": {},
            }

        path = course_paths[course_id]

        path["recommendation_score"] = max(
            path["recommendation_score"],
            recommendation["recommendation_score"]
        )

        for lesson_data in recommendation["recommended_lessons"]:

            lesson_id = lesson_data["lesson_id"]

            path["target_position"] = max(
                path["target_position"],
                lesson_data["position"]
            )

            skill_name = recommendation["skill_name"]

            path["matched_skills"].add(skill_name)

            if lesson_id not in path["lesson_matches"]:
                path["lesson_matches"][lesson_id] = []

            if skill_name not in path["lesson_matches"][lesson_id]:
                path["lesson_matches"][lesson_id].append(
                    skill_name
                )

    # Get the student's completed lessons.
    completed_lesson_ids = set(
        LessonProgress.objects.filter(
            student=student,
            is_completed=True
        ).values_list(
            "lesson_id",
            flat=True
        )
    )

    adaptive_paths = []

    # Process each recommended course.
    for course_id, path_data in course_paths.items():

        target_position = path_data["target_position"]

        if target_position == 0:
            continue

        # Get lessons in their original course sequence.
        lessons = Lesson.objects.filter(
            course_id=course_id,
            is_published=True,
            course__is_published=True,
            position__lte=target_position
        ).order_by("position")

        lesson_items = []

        current_lesson_assigned = False

        completed_count = 0
        remaining_count = 0
        estimated_remaining_minutes = 0

        for lesson in lessons:

            is_completed = (
                lesson.id in completed_lesson_ids
            )

            matched_skills = path_data[
                "lesson_matches"
            ].get(
                lesson.id,
                []
            )

            if is_completed:

                lesson_status = "completed"
                completed_count += 1

            elif not current_lesson_assigned:

                lesson_status = "current"
                current_lesson_assigned = True

                remaining_count += 1
                estimated_remaining_minutes += (
                    lesson.duration_minutes
                )

            else:

                lesson_status = "upcoming"

                remaining_count += 1
                estimated_remaining_minutes += (
                    lesson.duration_minutes
                )

            lesson_items.append({

                "lesson_id": lesson.id,

                "lesson_slug": lesson.slug,

                "lesson_title": lesson.title,

                "position": lesson.position,

                "duration_minutes": lesson.duration_minutes,

                "status": lesson_status,

                "is_completed": is_completed,

                "is_recommended": bool(matched_skills),

                "matched_skills": matched_skills,

                "reason": (
                    "Recommended based on your skill level."
                    if matched_skills
                    else "Complete this lesson to follow the recommended course sequence."
                ),

            })

        if not lesson_items:
            continue

        adaptive_paths.append({

            "course_id": path_data["course_id"],

            "course_title": path_data["course_title"],

            "course_category": path_data["course_category"],

            "course_difficulty": path_data["course_difficulty"],

            "recommendation_score": path_data[
                "recommendation_score"
            ],

            "matched_skills": sorted(
                path_data["matched_skills"]
            ),

            "total_lessons": len(lesson_items),

            "completed_lessons": completed_count,

            "remaining_lessons": remaining_count,

            "estimated_remaining_minutes": (
                estimated_remaining_minutes
            ),

            "lessons": lesson_items,

        })

    # Highest-priority course first.
    adaptive_paths.sort(
        key=lambda item: item["recommendation_score"],
        reverse=True
    )

    return {

        "student_id": student.id,

        "total_learning_paths": len(adaptive_paths),

        "learning_paths": adaptive_paths,

    }
