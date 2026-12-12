
import api from "./api";

// Fetch logged-in user's profile
export const getMyProfile = async () => {
    const response = await api.get("users/me/");
    return response.data;
};

// Fetch student's skills and proficiency
export const getMySkills = async () => {
    const response = await api.get("users/skills/");
    return response.data;
};

// Fetch student's learning goals
export const getMyLearningGoals = async () => {
    const response = await api.get("users/learning-goals/");
    return response.data;
};

// Fetch personalized learning recommendations
export const getMyRecommendations = async () => {
    const response = await api.get("users/recommendations/");
    return response.data;
};



// Fetch the student's adaptive learning path
export const getMyAdaptiveLearningPath = async () => {
    const response = await api.get("users/adaptive-learning-path/");
    return response.data;
};
