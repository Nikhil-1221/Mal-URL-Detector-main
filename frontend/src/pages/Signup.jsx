import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";

function Signup() {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleSignup = async (event) => {
    event.preventDefault();
    setError("");

    try {
      const response = await api.post("/signup", { name, email, password });
      localStorage.setItem("token", response.data.access_token);
      localStorage.setItem("userName", response.data.user_name);
      navigate("/dashboard");
    } catch (signupError) {
      setError(signupError.response?.data?.detail || "Signup failed");
    }
  };

  return (
    <div className="auth-wrapper">
      <form className="card" onSubmit={handleSignup}>
        <h2>Create Account</h2>
        <p style={{ color: "var(--text-muted)", marginBottom: "24px" }}>
          Join the platform to analyze URLs
        </p>

        <div className="input-group">
          <input
            type="text"
            placeholder="Full Name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            required
          />
        </div>
        <div className="input-group">
          <input
            type="email"
            placeholder="Email address"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />
        </div>
        <div className="input-group">
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
          />
        </div>

        <button type="submit">
          Sign Up <span style={{ fontFamily: "System-ui" }}>&rarr;</span>
        </button>

        {error && <div className="error">{error}</div>}
        
        <p style={{ marginTop: "16px" }}>
          Already have account? <Link to="/">Login</Link>
        </p>
      </form>
    </div>
  );
}

export default Signup;
