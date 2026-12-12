
import json
from unittest.mock import patch

from django.test import SimpleTestCase

from apps.ai_tutor.services import AITutorService


class AITutorServiceTests(SimpleTestCase):

    # -----------------------------------------
    # AI TUTOR TESTS
    # -----------------------------------------

    def test_empty_question_is_rejected(self):

        with self.assertRaises(ValueError):
            AITutorService.ask_tutor("")

    @patch(
        "apps.ai_tutor.services.AITutorService.generate_content"
    )
    def test_ai_tutor_returns_answer(self, mock_generate):

        mock_generate.return_value = (
            "A Python function is defined using def."
        )

        result = AITutorService.ask_tutor(
            "Explain Python functions."
        )

        self.assertEqual(
            result,
            "A Python function is defined using def."
        )

    @patch(
        "apps.ai_tutor.services.AITutorService.generate_content"
    )
    def test_ai_tutor_handles_service_failure(self, mock_generate):

        mock_generate.side_effect = RuntimeError(
            "Gemini is unavailable."
        )

        with self.assertRaises(RuntimeError):
            AITutorService.ask_tutor(
                "Explain Python functions."
            )

    # -----------------------------------------
    # QUIZ VALIDATION TESTS
    # -----------------------------------------

    def test_invalid_quiz_topic_is_rejected(self):

        with self.assertRaises(ValueError):
            AITutorService.generate_practice_quiz("")

    def test_invalid_question_count_is_rejected(self):

        with self.assertRaises(ValueError):
            AITutorService.generate_practice_quiz(
                topic="Python",
                question_count=20,
            )

    def test_invalid_difficulty_is_rejected(self):

        with self.assertRaises(ValueError):
            AITutorService.generate_practice_quiz(
                topic="Python",
                difficulty="expert",
            )

    # -----------------------------------------
    # ADAPTIVE DIFFICULTY TESTS
    # -----------------------------------------

    def test_beginner_difficulty(self):

        result = AITutorService.get_adaptive_difficulty(25)

        self.assertEqual(result, "beginner")

    def test_intermediate_difficulty(self):

        result = AITutorService.get_adaptive_difficulty(55)

        self.assertEqual(result, "intermediate")

    def test_advanced_difficulty(self):

        result = AITutorService.get_adaptive_difficulty(85)

        self.assertEqual(result, "advanced")

    def test_missing_proficiency_defaults_to_beginner(self):

        result = AITutorService.get_adaptive_difficulty(None)

        self.assertEqual(result, "beginner")

    # -----------------------------------------
    # AI QUIZ GENERATION TESTS
    # -----------------------------------------

    @patch(
        "apps.ai_tutor.services.AITutorService.generate_content"
    )
    def test_quiz_generation(self, mock_generate):

        mock_generate.return_value = json.dumps({
            "title": "Python Functions Quiz",
            "topic": "Python Functions",
            "difficulty": "beginner",
            "questions": [
                {
                    "question": "Which keyword defines a function?",
                    "options": [
                        "def",
                        "class",
                        "if",
                        "for",
                    ],
                    "correct_answer": 0,
                    "explanation": "The def keyword defines a function.",
                },
                {
                    "question": "Which statement returns a value?",
                    "options": [
                        "print",
                        "break",
                        "return",
                        "pass",
                    ],
                    "correct_answer": 2,
                    "explanation": "return sends a result to the caller.",
                },
            ],
        })

        result = AITutorService.generate_practice_quiz(
            topic="Python Functions",
            question_count=2,
            difficulty="beginner",
        )

        self.assertEqual(
            result["title"],
            "Python Functions Quiz",
        )

        self.assertEqual(
            len(result["questions"]),
            2,
        )

        self.assertEqual(
            result["questions"][0]["correct_answer"],
            0,
        )

        self.assertEqual(
            result["difficulty"],
            "beginner",
        )

    @patch(
        "apps.ai_tutor.services.AITutorService.generate_content"
    )
    def test_personalized_quiz_uses_adaptive_difficulty(
        self,
        mock_generate,
    ):

        mock_generate.return_value = json.dumps({
            "title": "Python Intermediate Quiz",
            "topic": "Python",
            "difficulty": "intermediate",
            "questions": [
                {
                    "question": "What is a Python function?",
                    "options": [
                        "A reusable block of code",
                        "A variable",
                        "A loop",
                        "A module",
                    ],
                    "correct_answer": 0,
                    "explanation": "A function is reusable code.",
                },
            ],
        })

        result = AITutorService.generate_practice_quiz(
            topic="Python",
            question_count=1,
            difficulty="beginner",
            skill_name="Python",
            proficiency_score=55,
        )

        self.assertEqual(
            result["difficulty"],
            "intermediate",
        )

    @patch(
        "apps.ai_tutor.services.AITutorService.generate_content"
    )
    def test_invalid_generated_json_is_rejected(
        self,
        mock_generate,
    ):

        mock_generate.return_value = "not valid json"

        with self.assertRaises(RuntimeError):
            AITutorService.generate_practice_quiz(
                topic="Python",
                question_count=1,
            )

    @patch(
        "apps.ai_tutor.services.AITutorService.generate_content"
    )
    def test_invalid_generated_answer_key_is_rejected(
        self,
        mock_generate,
    ):

        mock_generate.return_value = json.dumps({
            "title": "Python Quiz",
            "questions": [
                {
                    "question": "What is Python?",
                    "options": ["A", "B", "C", "D"],
                    "correct_answer": 5,
                    "explanation": "Invalid answer key.",
                },
            ],
        })

        with self.assertRaises(RuntimeError):
            AITutorService.generate_practice_quiz(
                topic="Python",
                question_count=1,
            )
