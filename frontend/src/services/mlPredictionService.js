
import api from "./api";

// Generate a new ML prediction
export const predictStudentPractice = async (studentData) => {
  const response = await api.post(
    "ml-predictions/predict/",
    studentData
  );

  return response.data;
};

// Retrieve the logged-in student's ML prediction history
export const getStudentPredictionHistory = async () => {
  const response = await api.get(
    "ml-predictions/history/"
  );

  return response.data;
};
