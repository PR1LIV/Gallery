import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { authApi, setToken } from "../api/client.js";

export default function LoginPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    try {
      const response = await authApi.post("/login", form);
      setToken(response.data.access_token);
      navigate("/gallery");
    } catch (err) {
      setError(err.response?.data?.detail || "Ошибка входа");
    }
  };

  return (
    <div className="card form-card mx-auto">
      <div className="card-body">
        <h2 className="mb-4">Вход</h2>
        {error && <div className="alert alert-danger">{error}</div>}
        <form onSubmit={submit}>
          <input className="form-control mb-3" placeholder="Username" value={form.username}
          onChange={(e) => setForm({ ...form, username: e.target.value })} />
          <input className="form-control mb-3" type="password" placeholder="Password"
          value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          <button className="btn btn-primary w-100">Войти</button>
        </form>
      </div>
    </div>
  );
}
