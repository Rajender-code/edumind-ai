import api from "./api";

export const loginUser = async (username, password) => {
    const response = await api.post("users/token/", {
        username,
        password,
    });

    return response.data;
};

export const logoutUser = () => {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
};