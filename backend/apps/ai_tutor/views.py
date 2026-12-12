
from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.utils import timezone

from drf_spectacular.utils import extend_schema

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.permissions import IsStudent
from apps.users.models import StudentSkill
from apps.users.skill_service import (
    recalculate_student_skill_progress,
)

from .models import (
    Conversation,
    ChatMessage,
    AIPracticeQuiz,
)

from .serializers import (
    AITutorQuestionSerializer,
    AITutorAnswerSerializer,
    ChatMessageSerializer,
    ConversationSerializer,
    ConversationCreateSerializer,
    AIQuizGenerateSerializer,
    AIQuizScoreSerializer,
)

from .services import AITutorService


# --------------------------------------------------
# 1. Existing AI Tutor API
# --------------------------------------------------

class AITutorAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    @extend_schema(
        request=AITutorQuestionSerializer,
        responses={200: AITutorAnswerSerializer},
        description="Ask EduMind AI a learning question.",
    )
    def post(self, request):

        serializer = AITutorQuestionSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        question = serializer.validated_data["question"]
        history = serializer.validated_data.get("history", [])

        try:
            answer = AITutorService.ask_tutor(
                question=question,
                history=history,
            )

            response_data = {
                "question": question,
                "answer": answer,
            }

            response_serializer = AITutorAnswerSerializer(
                data=response_data
            )
            response_serializer.is_valid(raise_exception=True)

            return Response(
                response_serializer.data,
                status=status.HTTP_200_OK,
            )

        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        except RuntimeError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


# --------------------------------------------------
# 2. List and Create Conversations
# --------------------------------------------------

class ConversationListCreateAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    @extend_schema(
        responses={200: ConversationSerializer(many=True)},
        description="List the current student's conversations.",
    )
    def get(self, request):

        conversations = Conversation.objects.filter(
            user=request.user
        ).order_by("-updated_at")

        serializer = ConversationSerializer(
            conversations,
            many=True,
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        request=ConversationCreateSerializer,
        responses={201: ConversationCreateSerializer},
        description="Create a new AI Tutor conversation.",
    )
    def post(self, request):

        serializer = ConversationCreateSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        conversation = serializer.save(user=request.user)

        response_serializer = ConversationCreateSerializer(
            conversation
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


# --------------------------------------------------
# 3. Retrieve or Delete One Conversation
# --------------------------------------------------

class ConversationDetailAPIView(APIView):

    serializer_class = ConversationSerializer

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    def get_conversation(self, request, pk):

        return Conversation.objects.filter(
            user=request.user,
            pk=pk,
        ).first()

    @extend_schema(
        responses={200: ConversationSerializer},
        description="Retrieve one conversation and its messages.",
    )
    def get(self, request, pk):

        conversation = self.get_conversation(request, pk)

        if conversation is None:
            return Response(
                {"error": "Conversation not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ConversationSerializer(conversation)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

    def delete(self, request, pk):

        conversation = self.get_conversation(request, pk)

        if conversation is None:
            return Response(
                {"error": "Conversation not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        conversation.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


# --------------------------------------------------
# 4. Send a Question and Save Both Messages
# --------------------------------------------------

class ConversationMessageAPIView(APIView):

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    @extend_schema(
        request=AITutorQuestionSerializer,
        responses={200: AITutorAnswerSerializer},
        description="Ask a question in a saved conversation.",
    )
    def post(self, request, pk):

        conversation = Conversation.objects.filter(
            user=request.user,
            pk=pk,
        ).first()

        if conversation is None:
            return Response(
                {"error": "Conversation not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = AITutorQuestionSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        question = serializer.validated_data["question"]

        previous_messages = list(
            conversation.messages.order_by(
                "-created_at",
                "-id",
            )[:10]
        )
        previous_messages.reverse()

        history = [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in previous_messages
        ]

        try:
            answer = AITutorService.ask_tutor(
                question=question,
                history=history,
            )

            with transaction.atomic():

                ChatMessage.objects.create(
                    conversation=conversation,
                    role="user",
                    content=question,
                )

                ChatMessage.objects.create(
                    conversation=conversation,
                    role="assistant",
                    content=answer,
                )

                if conversation.title == "New Chat":
                    conversation.title = question[:200]

                conversation.save()

            return Response(
                {
                    "question": question,
                    "answer": answer,
                },
                status=status.HTTP_200_OK,
            )

        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        except RuntimeError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


# --------------------------------------------------
# 5. Personalized AI Quiz Generation
# --------------------------------------------------

class AIQuizGenerateAPIView(APIView):

    serializer_class = AIQuizGenerateSerializer

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    @extend_schema(
        request=AIQuizGenerateSerializer,
        description=(
            "Generate and save a personalized AI practice quiz. "
            "Correct answers are never returned to the student."
        ),
    )
    def post(self, request):

        serializer = AIQuizGenerateSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        validated = serializer.validated_data

        topic = validated["topic"].strip()
        difficulty = validated["difficulty"]
        question_count = validated["question_count"]
        personalized = validated.get("personalized", True)

        skill = None
        proficiency_score = None
        skill_name = topic

        # Find the student's existing skill record.
        if personalized:

            skill = StudentSkill.objects.filter(
                user=request.user,
                skill_name__iexact=topic,
            ).first()

            if skill:
                skill_name = skill.skill_name
                proficiency_score = skill.proficiency_score

                difficulty = (
                    AITutorService.get_adaptive_difficulty(
                        proficiency_score
                    )
                )

        try:

            quiz_data = AITutorService.generate_practice_quiz(
                topic=topic,
                question_count=question_count,
                difficulty=difficulty,
                skill_name=skill_name,
                proficiency_score=proficiency_score,
            )

            # Save the original answer key privately in PostgreSQL.
            saved_quiz = AIPracticeQuiz.objects.create(
                user=request.user,
                title=quiz_data["title"],
                topic=topic,
                skill_name=skill_name,
                difficulty=quiz_data["difficulty"],
                questions=quiz_data["questions"],
                total_questions=len(quiz_data["questions"]),
            )

            # Never expose correct answers or explanations
            # before the student submits the quiz.
            student_questions = [
                {
                    "question": question["question"],
                    "options": question["options"],
                }
                for question in quiz_data["questions"]
            ]

            return Response(
                {
                    "quiz_id": saved_quiz.id,
                    "title": saved_quiz.title,
                    "topic": saved_quiz.topic,
                    "skill_name": saved_quiz.skill_name,
                    "difficulty": saved_quiz.difficulty,
                    "proficiency_score": proficiency_score,
                    "questions": student_questions,
                },
                status=status.HTTP_201_CREATED,
            )

        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        except RuntimeError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


# --------------------------------------------------
# 6. Secure AI Quiz Submission and Auto-Grading
# --------------------------------------------------

class AIQuizScoreAPIView(APIView):

    serializer_class = AIQuizScoreSerializer

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    @extend_schema(
        request=AIQuizScoreSerializer,
        description=(
            "Grade a saved AI practice quiz using its original "
            "server-side answer key."
        ),
    )
    def post(self, request):

        serializer = AIQuizScoreSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        validated = serializer.validated_data

        quiz_id = validated["quiz_id"]
        answers = validated["answers"]

        try:

            with transaction.atomic():

                quiz = (
                    AIPracticeQuiz.objects
                    .select_for_update()
                    .filter(
                        pk=quiz_id,
                        user=request.user,
                    )
                    .first()
                )

                if quiz is None:
                    return Response(
                        {"error": "Quiz not found."},
                        status=status.HTTP_404_NOT_FOUND,
                    )

                if quiz.status == "graded":
                    return Response(
                        {
                            "error": (
                                "This quiz has already been submitted."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                questions = quiz.questions

                if (
                    not isinstance(questions, list)
                    or not questions
                ):
                    return Response(
                        {"error": "Saved quiz questions are invalid."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                expected_keys = {
                    str(index)
                    for index in range(len(questions))
                }

                if set(answers.keys()) != expected_keys:
                    return Response(
                        {
                            "error": (
                                "Please answer every question exactly once."
                            )
                        },
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                score = 0
                results = []
                strengths = []
                weaknesses = []

                # Grade answers using the server-side key.
                for index, question in enumerate(questions):

                    student_answer = answers[str(index)]
                    correct_answer = question.get("correct_answer")

                    if (
                        not isinstance(correct_answer, int)
                        or isinstance(correct_answer, bool)
                        or correct_answer not in range(4)
                    ):
                        raise ValueError(
                            "The saved quiz answer key is invalid."
                        )

                    is_correct = (
                        student_answer == correct_answer
                    )

                    if is_correct:
                        score += 1
                        strengths.append(question["question"])
                    else:
                        weaknesses.append(question["question"])

                    results.append(
                        {
                            "question": question["question"],
                            "selected_answer": student_answer,
                            "is_correct": is_correct,
                            "correct_answer": correct_answer,
                            "explanation": question["explanation"],
                        }
                    )

                # Calculate final percentage.
                total = len(questions)

                percentage = (
                    Decimal(score) * Decimal("100")
                    / Decimal(total)
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP,
                )

                # Save the graded quiz.
                quiz.answers = answers
                quiz.score = score
                quiz.total_questions = total
                quiz.percentage = percentage
                quiz.status = "graded"
                quiz.completed_at = timezone.now()

                quiz.save(
                    update_fields=[
                        "answers",
                        "score",
                        "total_questions",
                        "percentage",
                        "status",
                        "completed_at",
                    ]
                )

                # Recalculate combined student skill progress.
                skill_name = quiz.skill_name or quiz.topic

                skill = recalculate_student_skill_progress(
                    student=request.user,
                    skill_name=skill_name,
                )

                if skill is None:
                    raise ValueError(
                        "Unable to calculate student skill progress."
                    )

            # Generate personalized feedback.
            if percentage >= 80:
                feedback = (
                    "Excellent work! You have demonstrated "
                    "strong understanding of this topic."
                )

            elif percentage >= 60:
                feedback = (
                    "Good effort! Review the incorrect answers "
                    "to strengthen your understanding."
                )

            else:
                feedback = (
                    "Keep practising! Review the explanations "
                    "and revisit the fundamentals of this topic."
                )

            # Return final quiz result.
            return Response(
                {
                    "quiz_id": quiz.id,
                    "topic": quiz.topic,
                    "skill_name": skill_name,
                    "difficulty": quiz.difficulty,
                    "score": score,
                    "total_questions": total,
                    "percentage": float(percentage),
                    "passed": percentage >= Decimal("60.00"),
                    "feedback": feedback,
                    "strengths": strengths,
                    "weaknesses": weaknesses,
                    "skill_progress": {
                        "proficiency_score": skill.proficiency_score,
                        "questions_attempted": skill.questions_attempted,
                        "correct_answers": skill.correct_answers,
                        "status": skill.status,
                    },
                    "results": results,
                },
                status=status.HTTP_200_OK,
            )

        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_BAD_REQUEST,
            )
