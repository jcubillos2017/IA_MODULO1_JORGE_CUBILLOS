import axios from "axios";

// Sin inicio de sesión: el backend no pide credenciales, así que no se
// envían tokens ni hay lógica de refresco.
const axiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
});

export default axiosInstance;
