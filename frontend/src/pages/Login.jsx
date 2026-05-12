import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../api";

function Login() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleLogin = async (event) => {
    event.preventDefault();
    setError("");

    try {
      const response = await api.post("/login", { email, password });
      localStorage.setItem("token", response.data.access_token);
      localStorage.setItem("userName", response.data.user_name);
      navigate("/dashboard");
    } catch (loginError) {
      setError(loginError.response?.data?.detail || "Login failed");
    }
  };

  return (
    <div className="auth-wrapper">
      <form className="card" onSubmit={handleLogin}>
        <h2>Welcome Back</h2>
        <p style={{ color: "var(--text-muted)", marginBottom: "24px" }}>
          Log in to analyze URLs
        </p>
        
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
          Login <span style={{ fontFamily: "System-ui" }}>&rarr;</span>
        </button>
        
        {error && <div className="error">{error}</div>}
        
        <p style={{ marginTop: "16px" }}>
          New user? <Link to="/signup">Create account</Link>
        </p>
      </form>
    </div>
  );
}

export default Login;
