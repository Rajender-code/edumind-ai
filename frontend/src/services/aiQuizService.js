
import api from "./api";

// Generate and save a personalized AI quiz.
export const generateAIQuiz = async ({
  topic,
  difficulty,
  question_count,
  personalized = true,
}) => {
  const response = await api.post("ai-tutor/generate-quiz/", {
    topic,
    difficulty,
    question_count,
    personalized,
  });

  return response.data;
};

// Submit only the saved quiz ID and selected answers.
// The backend retrieves the original answer key.
export const scoreAIQuiz = async ({
  quiz_id,
  answers,
}) => {
  const response = await api.post("ai-tutor/score-quiz/", {
    quiz_id,
    answers,
  });

  return response.data;
};
