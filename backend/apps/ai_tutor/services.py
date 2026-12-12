
import json
import logging
import os

from django.conf import settings
from dotenv import load_dotenv
from google import genai
from google.genai import errors


logger = logging.getLogger(__name__)

load_dotenv(settings.BASE_DIR / ".env")


class AITutorService:

    # -----------------------------------------
    # GEMINI CONFIGURATION
    # -----------------------------------------

    @staticmethod
    def get_client():

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "Gemini API key is not configured."
            )

        return genai.Client(api_key=api_key)

    @staticmethod
    def get_model():

        return os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite",
        )

    @staticmethod
    def generate_content(prompt, json_response=False):

        try:
            client = AITutorService.get_client()

            config = None

            if json_response:
                config = {
                    "response_mime_type": "application/json",
                }

            response = client.models.generate_content(
                model=AITutorService.get_model(),
                contents=prompt,
                config=config,
            )

            response_text = response.text

            if not response_text or not response_text.strip():
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            return response_text.strip()

        except errors.APIError as error:

            logger.exception(
                "Gemini API error. Status: %s",
                getattr(error, "code", "Unknown"),
            )

            raise RuntimeError(
                "The Gemini AI service is temporarily unavailable. "
                "Please try again later."
            ) from error

    # -----------------------------------------
    # AI TUTOR
    # -----------------------------------------

    @staticmethod
    def ask_tutor(question, history=None):

        if not isinstance(question, str) or not question.strip():
            raise ValueError(
                "Please enter a valid question."
            )

        history = history or []

        conversation = []

        for message in history:

            if not isinstance(message, dict):
                continue

            role = (
                "Student"
                if message.get("role") == "user"
                else "EduMind AI"
            )

            content = message.get("content", "")

            conversation.append(
                f"{role}: {content}"
            )

        conversation_text = "\n\n".join(conversation)

        prompt = f"""
You are EduMind AI, a friendly personal learning tutor.

Your responsibilities:
- Explain concepts using simple language.
- Provide practical examples.
- Explain code step by step.
- Give exercises when appropriate.
- Use Markdown formatting.
- Remember the current conversation context.
- Be accurate and educational.

Previous conversation:

{conversation_text}

Latest student question:

{question}

Respond helpfully to the latest question.
"""

        answer = AITutorService.generate_content(prompt)

        logger.info("AI Tutor successfully generated a response.")

        return answer

    # -----------------------------------------
    # ADAPTIVE QUIZ DIFFICULTY
    # -----------------------------------------

    @staticmethod
    def get_adaptive_difficulty(proficiency_score):

        if proficiency_score is None:
            return "beginner"

        try:
            score = float(proficiency_score)
        except (TypeError, ValueError):
            return "beginner"

        if score < 40:
            return "beginner"

        if score < 70:
            return "intermediate"

        return "advanced"

    # -----------------------------------------
    # AI-GENERATED PERSONALIZED PRACTICE QUIZ
    # -----------------------------------------

    @staticmethod
    def generate_practice_quiz(
        topic,
        question_count=5,
        difficulty="beginner",
        skill_name=None,
        proficiency_score=None,
    ):

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError(
                "Please provide a valid quiz topic."
            )

        if (
            not isinstance(question_count, int)
            or isinstance(question_count, bool)
            or not 1 <= question_count <= 10
        ):
            raise ValueError(
                "Question count must be between 1 and 10."
            )

        allowed_difficulties = [
            "beginner",
            "intermediate",
            "advanced",
        ]

        if difficulty not in allowed_difficulties:
            raise ValueError("Invalid quiz difficulty.")

        # Use adaptive difficulty when student proficiency is supplied.
        if proficiency_score is not None:
            difficulty = AITutorService.get_adaptive_difficulty(
                proficiency_score
            )

        skill_context = ""

        if skill_name:
            skill_context = f"""
Student skill being evaluated: {skill_name}
Current proficiency: {proficiency_score}%
Focus on measuring the student's understanding of this skill.
"""

        prompt = f"""
You are EduMind AI, an expert programming tutor.

Generate a personalized multiple-choice practice quiz.

Topic: {topic}
Difficulty: {difficulty}
Number of questions: {question_count}

{skill_context}

Requirements:
1. Every question must be relevant to the topic.
2. Each question must have exactly four options.
3. Exactly one option must be correct.
4. Provide a clear educational explanation.
5. Do not repeat questions.
6. Use practical examples where appropriate.
7. Match the selected difficulty.
8. Avoid ambiguous questions.
9. Do not include multiple correct answers.

Return ONLY valid JSON in this structure:

{{
    "title": "Quiz title",
    "topic": "{topic}",
    "difficulty": "{difficulty}",
    "questions": [
        {{
            "question": "Question text",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
            "correct_answer": 0,
            "explanation": "Explanation of the correct answer"
        }}
    ]
}}

The correct_answer must be an integer from 0 to 3.

Generate exactly {question_count} questions.
"""

        response_text = AITutorService.generate_content(
            prompt,
            json_response=True,
        )

        try:
            quiz_data = json.loads(response_text)

        except json.JSONDecodeError as error:

            logger.exception(
                "Gemini returned invalid quiz JSON."
            )

            raise RuntimeError(
                "The AI generated an invalid quiz. Please try again."
            ) from error

        if not isinstance(quiz_data, dict):
            raise RuntimeError(
                "The AI returned an invalid quiz format."
            )

        questions = quiz_data.get("questions")

        if (
            not isinstance(questions, list)
            or len(questions) != question_count
        ):
            raise RuntimeError(
                "The generated quiz has an incorrect number of questions."
            )

        validated_questions = []

        for question in questions:

            if not isinstance(question, dict):
                raise RuntimeError(
                    "The AI generated an invalid question."
                )

            question_text = question.get("question")

            if (
                not isinstance(question_text, str)
                or not question_text.strip()
            ):
                raise RuntimeError(
                    "The AI generated an empty question."
                )

            options = question.get("options")

            if (
                not isinstance(options, list)
                or len(options) != 4
                or not all(
                    isinstance(option, str) and option.strip()
                    for option in options
                )
            ):
                raise RuntimeError(
                    "Each question must contain exactly four valid options."
                )

            correct_answer = question.get("correct_answer")

            if (
                not isinstance(correct_answer, int)
                or isinstance(correct_answer, bool)
                or correct_answer not in range(4)
            ):
                raise RuntimeError(
                    "The AI generated an invalid answer key."
                )

            explanation = question.get("explanation")

            if (
                not isinstance(explanation, str)
                or not explanation.strip()
            ):
                raise RuntimeError(
                    "The AI generated an invalid explanation."
                )

            validated_questions.append({
                "question": question_text.strip(),
                "options": [
                    option.strip() for option in options
                ],
                "correct_answer": correct_answer,
                "explanation": explanation.strip(),
            })

        title = quiz_data.get("title")

        if not isinstance(title, str) or not title.strip():
            title = f"{topic.strip()} Practice Quiz"

        logger.info(
            "Personalized AI quiz generated. "
            "Topic: %s, Difficulty: %s, Questions: %s",
            topic,
            difficulty,
            question_count,
        )

        return {
            "title": title.strip(),
            "topic": topic.strip(),
            "difficulty": difficulty,
            "questions": validated_questions,
        }
