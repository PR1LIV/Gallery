import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { authApi, setToken } from "../api/client.js";

function getErrorMessage(err) {
  const detail = err.response?.data?.detail;

  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        const field = item.loc?.[item.loc.length - 1];

        if (field) {
          return `${field}: ${item.msg}`;
        }

        return item.msg;
      })
      .join(", ");
  }

  if (typeof detail === "string") {
    return detail;
  }

  return "Ошибка регистрации";
}

export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ username: "", email: "", password: "" });
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    setError("");
    try {
      await authApi.post("/register", form);

      const loginData = {
        username: form.username,
        password: form.password,
      };
      const response = await authApi.post("/login", loginData);

      setToken(response.data.access_token);
      navigate("/gallery");
    } catch (err) {
      setError(getErrorMessage(err));
    }
  };

  return (
    <div className="card form-card mx-auto">
      <div className="card-body">
        <h2 className="mb-4">Регистрация</h2>
        {error && <div className="alert alert-danger">{error}</div>}
        <form onSubmit={submit}>
          <input className="form-control mb-3" placeholder="Username" value={form.username}
          onChange={(e) => setForm({ ...form, username: e.target.value })} />
          <input className="form-control mb-3" placeholder="Email" value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <input className="form-control mb-3" type="password" placeholder="Password"
          value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          <button className="btn btn-primary w-100">Создать аккаунт</button>
        </form>
      </div>
    </div>
  );
}
