
import { useState } from "react";
import { loginUser } from "../services/authService";

function Login() {
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const [message, setMessage] = useState("");
    const [messageType, setMessageType] = useState("danger");
    const [loading, setLoading] = useState(false);

    const handleLogin = async (e) => {
        e.preventDefault();

        setMessage("");

        const cleanUsername = username.trim();

        // Frontend validation
        if (!cleanUsername || !password) {
            setMessageType("warning");
            setMessage("Please enter both username and password.");
            return;
        }

        setLoading(true);

        try {
            const data = await loginUser(cleanUsername, password);

            // Validate authentication response
            if (!data.access || !data.refresh) {
                throw new Error("Invalid authentication response.");
            }

            // Store JWT tokens
            localStorage.setItem("access", data.access);
            localStorage.setItem("refresh", data.refresh);

            setMessageType("success");
            setMessage("Login successful! Redirecting...");

            // Redirect to dashboard
            window.location.href = "/dashboard";

        } catch (error) {
            console.error("Login error:", error);

            let errorMessage = "Login failed. Please try again.";

            if (error.response) {
                const detail = error.response.data?.detail;

                if (detail) {
                    errorMessage = detail;
                } else if (error.response.status === 401) {
                    errorMessage = "Invalid username or password.";
                } else {
                    errorMessage = "Unable to log in. Please check your details.";
                }
            } else if (error.request) {
                errorMessage =
                    "Cannot connect to the server. Please check your backend.";
            } else if (error.message === "Invalid authentication response.") {
                errorMessage = error.message;
            }

            setMessageType("danger");
            setMessage(errorMessage);

        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container min-vh-100 d-flex justify-content-center align-items-center">

            <div
                className="card shadow border-0 p-4"
                style={{ width: "100%", maxWidth: "430px", borderRadius: "15px" }}
            >

                <div className="text-center mb-4">

                    <i className="bi bi-mortarboard-fill text-primary display-3"></i>

                    <h2 className="fw-bold mt-2">EduMind AI</h2>

                    <p className="text-secondary">
                        Intelligent Personalized Learning Platform
                    </p>

                </div>

                <h4 className="mb-3">Welcome Back!</h4>

                <form onSubmit={handleLogin} noValidate>

                    {/* Username */}
                    <div className="mb-3">

                        <label htmlFor="username" className="form-label fw-semibold">
                            Username
                        </label>

                        <input
                            id="username"
                            type="text"
                            className="form-control form-control-lg"
                            placeholder="Enter your username"
                            value={username}
                            onChange={(e) => setUsername(e.target.value)}
                            autoComplete="username"
                            required
                            disabled={loading}
                        />

                    </div>

                    {/* Password */}
                    <div className="mb-3">

                        <label htmlFor="password" className="form-label fw-semibold">
                            Password
                        </label>

                        <input
                            id="password"
                            type="password"
                            className="form-control form-control-lg"
                            placeholder="Enter your password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            autoComplete="current-password"
                            required
                            disabled={loading}
                        />

                    </div>

                    {/* Error / Success Message */}
                    {message && (
                        <div
                            className={`alert alert-${messageType}`}
                            role="alert"
                        >
                            {message}
                        </div>
                    )}

                    {/* Login Button */}
                    <button
                        type="submit"
                        className="btn btn-primary btn-lg w-100"
                        disabled={loading}
                    >

                        {loading ? (
                            <>
                                <span
                                    className="spinner-border spinner-border-sm me-2"
                                    aria-hidden="true"
                                ></span>
                                Logging in...
                            </>
                        ) : (
                            <>
                                <i className="bi bi-box-arrow-in-right me-2"></i>
                                Login
                            </>
                        )}

                    </button>

                </form>

                <div className="text-center mt-4">
                    <small className="text-secondary">
                        Learn smarter. Grow faster. Powered by EduMind AI.
                    </small>
                </div>

            </div>

        </div>
    );
}

export default Login;
