import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { authHeader, galleryApi, getImageUrl } from "../api/client.js";

export default function GalleryPage() {
  const [images, setImages] = useState([]);
  const [error, setError] = useState("");

  const loadImages = async () => {
    setError("");
    try {
      const response = await galleryApi.get("/images", authHeader());
      setImages(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Не удалось загрузить галерею. Проверьте вход в аккаунт.");
    }
  };

  const deleteImage = async (id) => {
    await galleryApi.delete(`/images/${id}`, authHeader());
    await loadImages();
  };

  useEffect(() => {
    loadImages();
  }, []);

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <h2>Моя галерея</h2>
        <Link to="/upload" className="btn btn-primary">Загрузить изображение</Link>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}

      <div className="row g-4">
        {images.map((image) => (
          <div className="col-md-4" key={image.id}>
            <div className="card image-card h-100">
              <img src={getImageUrl(image.filepath)} className="card-img-top" alt={image.filename} />
              <div className="card-body">
                <h5 className="card-title">{image.filename}</h5>
                <p className="text-muted small">{new Date(image.created_at).toLocaleString()}</p>
                <button className="btn btn-outline-danger btn-sm" onClick={() => deleteImage(image.id)}>Удалить</button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {!images.length && !error && <p className="text-muted">Пока изображений нет.</p>}
    </div>
  );
}
