import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter, Link, Route, Routes, useNavigate } from "react-router-dom";
import "bootstrap/dist/css/bootstrap.min.css";
import "./style.css";
import LoginPage from "./pages/LoginPage.jsx";
import RegisterPage from "./pages/RegisterPage.jsx";
import GalleryPage from "./pages/GalleryPage.jsx";
import UploadPage from "./pages/UploadPage.jsx";
import { logout } from "./api/client.js";

function HomePage() {
  return (
    <div className="hero text-center">
      <h1>FastAPI Gallery</h1>
      <p className="lead">Веб-приложение для загрузки и хранения изображений.</p>
      <Link className="btn btn-primary me-2" to="/register">Регистрация</Link>
      <Link className="btn btn-outline-primary" to="/login">Войти</Link>
    </div>
  );
}

function Layout() {
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <>
      <nav className="navbar navbar-expand-lg navbar-dark bg-dark px-4">
        <Link className="navbar-brand" to="/">FastAPI Gallery</Link>
        <div className="ms-auto d-flex gap-2">
          <Link className="btn btn-outline-light btn-sm" to="/gallery">Галерея</Link>
          <Link className="btn btn-outline-light btn-sm" to="/upload">Загрузить</Link>
          <Link className="btn btn-light btn-sm" to="/login">Войти</Link>
          <button className="btn btn-danger btn-sm" onClick={handleLogout}>Выйти</button>
        </div>
      </nav>
      <main className="container py-5">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/gallery" element={<GalleryPage />} />
          <Route path="/upload" element={<UploadPage />} />
        </Routes>
      </main>
    </>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <BrowserRouter>
      <Layout />
    </BrowserRouter>
  </React.StrictMode>
);
