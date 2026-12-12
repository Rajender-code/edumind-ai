
import api from "./api";

export const getAdminDashboard = async () => {
    const response = await api.get("analytics/admin/");
    return response.data;
};

export const getInstructorDashboard = async () => {
    const response = await api.get("analytics/instructor/");
    return response.data;
};

export const getStudentDashboard = async () => {
    const response = await api.get("analytics/student/");
    return response.data;
};

// Student Learning Insights
export const getStudentLearningInsights = async () => {
    const response = await api.get("analytics/student/insights/");
    return response.data;
};
