
import { useEffect, useState } from "react";
import { getMyProfile } from "../services/userService";

function Profile() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const data = await getMyProfile();
        setProfile(data);
      } catch (err) {
        console.error("Profile API error:", err);
        setError("Unable to load your profile.");
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, []);

  if (loading) {
    return <p className="text-center mt-5">Loading profile...</p>;
  }

  if (error) {
    return <div className="alert alert-danger">{error}</div>;
  }

  if (!profile) {
    return <div className="alert alert-warning">Profile not found.</div>;
  }

  return (
    <div className="container-fluid">
      <h2 className="fw-bold mb-4">My Profile</h2>

      <div className="card shadow-sm border-0" style={{ maxWidth: "650px" }}>
        <div className="card-body p-4">

          <div className="text-center mb-4">
            <i className="bi bi-person-circle display-1 text-primary"></i>
            <h4 className="mt-2">{profile.username}</h4>
            <span className="badge bg-primary">
              {profile.role}
            </span>
          </div>

          <hr />

          <p>
            <strong>Username:</strong> {profile.username}
          </p>

          <p>
            <strong>Email:</strong> {profile.email}
          </p>

          <p>
            <strong>Role:</strong> {profile.role}
          </p>

          <p>
            <strong>Phone:</strong> {profile.phone || "Not provided"}
          </p>

          <p className="mb-0">
            <strong>Bio:</strong> {profile.bio || "No bio added yet."}
          </p>

        </div>
      </div>
    </div>
  );
}

export default Profile;
