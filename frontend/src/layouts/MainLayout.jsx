
import { useEffect, useState } from "react";
import { Link, Outlet, useLocation } from "react-router-dom";

import Logout from "../components/Logout";
import { getMyProfile } from "../services/userService";

function MainLayout() {
    const [menuOpen, setMenuOpen] = useState(false);
    const [profile, setProfile] = useState(null);
    const [loading, setLoading] = useState(true);
    const [profileError, setProfileError] = useState(false);

    const location = useLocation();

    // Fetch logged-in user's profile
    useEffect(() => {
        let mounted = true;

        const fetchProfile = async () => {
            try {
                const data = await getMyProfile();

                if (mounted) {
                    setProfile(data);
                    setProfileError(false);
                }
            } catch (error) {
                console.error("Unable to load user profile:", error);

                if (mounted) {
                    setProfileError(true);
                }
            } finally {
                if (mounted) {
                    setLoading(false);
                }
            }
        };

        fetchProfile();

        return () => {
            mounted = false;
        };
    }, []);

    // Close mobile menu after navigation
    const closeMenu = () => {
        setMenuOpen(false);
    };

    // Get user role
    const role = profile?.role?.toLowerCase() || "user";

    const roleLabels = {
        student: "Student",
        instructor: "Instructor",
        admin: "Administrator",
    };

    // Navigation items
    const navigation = [
        {
            label:
                role === "admin"
                    ? "Admin Dashboard"
                    : role === "instructor"
                    ? "Instructor Dashboard"
                    : "Dashboard",
            path: "/dashboard",
            icon: "bi-speedometer2",
        },
        {
            label: "Courses",
            path: "/courses",
            icon: "bi-book",
        },
        {
            label: "AI Tutor",
            path: "/ai-tutor",
            icon: "bi-robot",
        },
        {
            label: "Knowledge Chat",
            path: "/knowledge-chat",
            icon: "bi-journal-richtext",
        },
        {
            label: "AI Quiz",
            path: "/ai-quiz",
            icon: "bi-patch-question",
        },
        {
            label: "Profile",
            path: "/profile",
            icon: "bi-person",
        },
    ];

    // Reusable navigation component
    const renderNavigation = (mobile = false) => (
        <nav className="nav flex-column gap-2">
            {navigation.map((item) => {
                const isActive =
                    location.pathname === item.path ||
                    (
                        item.path === "/courses" &&
                        location.pathname.startsWith("/courses/")
                    );

                return (
                    <Link
                        key={item.path}
                        className={`nav-link text-white ${
                            isActive ? "active" : ""
                        }`}
                        to={item.path}
                        onClick={mobile ? closeMenu : undefined}
                    >
                        <i className={`bi ${item.icon} me-2`}></i>
                        {item.label}
                    </Link>
                );
            })}
        </nav>
    );

    return (
        <div className="app-layout d-flex min-vh-100">

            {/* Desktop Sidebar */}
            <aside className="desktop-sidebar bg-dark text-white p-3 d-none d-lg-flex flex-column">

                <h4 className="mb-4 fw-bold">
                    <i className="bi bi-mortarboard-fill me-2"></i>
                    EduMind AI
                </h4>

                {renderNavigation()}

                <div className="mt-auto border-top border-secondary pt-3">

                    <div className="fw-semibold">
                        {loading
                            ? "Loading profile..."
                            : profile?.username || "User"}
                    </div>

                    <small className="text-white-50">
                        {profileError
                            ? "Profile unavailable"
                            : roleLabels[role] || "User"}
                    </small>

                </div>

            </aside>

            {/* Main Content */}
            <main className="main-content flex-grow-1">

                {/* Mobile Header */}
                <header className="mobile-header d-lg-none bg-dark text-white p-3">

                    <div className="d-flex justify-content-between align-items-center">

                        <h5 className="mb-0 fw-bold">
                            <i className="bi bi-mortarboard-fill me-2"></i>
                            EduMind AI
                        </h5>

                        <button
                            className="btn btn-outline-light"
                            type="button"
                            onClick={() => setMenuOpen(!menuOpen)}
                            aria-label="Toggle navigation menu"
                            aria-expanded={menuOpen}
                        >
                            <i
                                className={`bi ${
                                    menuOpen ? "bi-x-lg" : "bi-list"
                                } fs-5`}
                            ></i>
                        </button>

                    </div>

                    {/* Mobile Navigation */}
                    {menuOpen && (
                        <div className="mobile-navigation mt-3">

                            <div className="mb-3 border-bottom border-secondary pb-3">

                                <div className="fw-semibold">
                                    {profile?.username || "User"}
                                </div>

                                <small className="text-white-50">
                                    {roleLabels[role] || "User"}
                                </small>

                            </div>

                            {renderNavigation(true)}

                        </div>
                    )}

                </header>

                {/* Desktop Header */}
                <header className="desktop-header bg-white border-bottom p-3 d-none d-lg-flex justify-content-between align-items-center">

                    <h5 className="mb-0">
                        Learning Platform
                    </h5>

                    <div className="d-flex align-items-center gap-3">

                        <span className="text-secondary small">
                            {loading
                                ? "Loading..."
                                : profile?.username || "User"}
                        </span>

                        <span className="badge bg-primary">
                            {roleLabels[role] || "User"}
                        </span>

                        <Logout />

                    </div>

                </header>

                {/* Mobile Page Header */}
                <header className="mobile-page-header bg-white border-bottom p-3 d-flex d-lg-none justify-content-between align-items-center">

                    <span className="fw-semibold">
                        Learning Platform
                    </span>

                    <Logout />

                </header>

                {/* Page Content */}
                <div className="container-fluid responsive-page-content p-4">

                    <Outlet />

                </div>

            </main>

        </div>
    );
}

export default MainLayout;
