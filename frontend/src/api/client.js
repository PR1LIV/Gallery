import axios from "axios";

const API_URL = "http://127.0.0.1:8010";

const authUrl = `${API_URL}/auth`;
const galleryUrl = `${API_URL}/gallery`;

export const authApi = axios.create({
  baseURL: authUrl,
});

export const galleryApi = axios.create({
  baseURL: galleryUrl,
});

export const getImageUrl = (path) => `${API_URL}${path}`;

export const getToken = () => localStorage.getItem("token");

export const setToken = (token) => localStorage.setItem("token", token);

export const logout = () => localStorage.removeItem("token");

export const authHeader = () => ({
  headers: {
    Authorization: `Bearer ${getToken()}`,
  },
});
