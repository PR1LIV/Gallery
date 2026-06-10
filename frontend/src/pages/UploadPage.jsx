import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { authHeader, galleryApi } from "../api/client.js";

export default function UploadPage() {
  const navigate = useNavigate();
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");

  const submit = async (event) => {
    event.preventDefault();
    setError("");

    if (!file) {
      setError("Выберите файл");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      await galleryApi.post("/upload", formData, {
        ...authHeader(),
        headers: {
          ...authHeader().headers,
          "Content-Type": "multipart/form-data",
        },
      });
      navigate("/gallery");
    } catch (err) {
      setError(err.response?.data?.detail || "Ошибка загрузки");
    }
  };

  return (
    <div className="card form-card mx-auto">
      <div className="card-body">
        <h2 className="mb-4">Загрузка изображения</h2>
        {error && <div className="alert alert-danger">{error}</div>}
        <form onSubmit={submit}>
          <input className="form-control mb-3" type="file" accept="image/*"
          onChange={(e) => setFile(e.target.files[0])} />
          <button className="btn btn-primary w-100">Загрузить</button>
        </form>
      </div>
    </div>
  );
}
