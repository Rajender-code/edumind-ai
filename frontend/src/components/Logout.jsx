import { useNavigate } from "react-router-dom";
import { logoutUser } from "../services/authService";

function Logout() {
    const navigate = useNavigate();

    const handleLogout = () => {
        logoutUser();
        navigate("/login");
    };

    return (
        <button onClick={handleLogout}>
            Logout
        </button>
    );
}

export default Logout;