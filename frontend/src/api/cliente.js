/**
 * Cliente HTTP con JWT (RF-05).
 *
 * - Antes de cada petición agrega "Authorization: Bearer <access>".
 * - Si la API responde 401 porque el access expiró, pide uno nuevo a /auth/refresh/
 *   y repite la petición original sin que el usuario lo note.
 * - Si varias peticiones fallan al mismo tiempo, todas esperan UNA sola renovación.
 * - Si la renovación también falla, borra la sesión y avisa a AuthContext,
 *   que manda al usuario a la pantalla de inicio de sesión.
 */
import axios from "axios";

export const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

export const tokens = {
  access: () => localStorage.getItem("access"),
  refresh: () => localStorage.getItem("refresh"),
  guardar({ access, refresh }) {
    if (access) localStorage.setItem("access", access);
    if (refresh) localStorage.setItem("refresh", refresh);
  },
  borrar() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
  },
};

const api = axios.create({ baseURL: API_URL, timeout: 60000 });

api.interceptors.request.use((config) => {
  const access = tokens.access();
  if (access) config.headers.Authorization = `Bearer ${access}`;
  return config;
});

let avisarSesionExpirada = () => {};
export function alExpirarSesion(fn) {
  avisarSesionExpirada = fn;
}

let renovacion = null; // promesa compartida mientras se renueva

async function renovarAccess() {
  // axios "limpio": esta llamada no debe pasar por el interceptor
  const { data } = await axios.post(`${API_URL}/auth/refresh/`, { refresh: tokens.refresh() });
  tokens.guardar(data); // access nuevo (y refresh nuevo, porque la API rota el refresh)
  return data.access;
}

api.interceptors.response.use(
  (respuesta) => respuesta,
  async (error) => {
    const original = error.config;
    const esLogin = original?.url?.includes("/auth/");
    if (error.response?.status === 401 && !esLogin && !original._reintento) {
      original._reintento = true;
      if (!tokens.refresh()) {
        avisarSesionExpirada();
        return Promise.reject(error);
      }
      try {
        renovacion ??= renovarAccess().finally(() => (renovacion = null));
        const nuevo = await renovacion;
        original.headers.Authorization = `Bearer ${nuevo}`;
        return api(original); // reintento con el token nuevo
      } catch (e) {
        tokens.borrar();
        avisarSesionExpirada();
        return Promise.reject(e);
      }
    }
    return Promise.reject(error);
  },
);

/** Mensaje general de un error de la API (para errores que no son de un campo). */
export function mensajeError(error) {
  const data = error?.response?.data;
  if (!error?.response) return "No se pudo conectar con el servidor. Intenta de nuevo.";
  if (data?.detail) return data.detail;
  if (data?.items) return [].concat(data.items).join(" ");
  if (data?.non_field_errors) return data.non_field_errors.join(" ");
  if (error.response.status >= 500) return "Error del servidor. Intenta más tarde.";
  return "Revisa los datos ingresados.";
}

/** Errores por campo que devuelve DRF: { campo: ["mensaje"] } -> { campo: "mensaje" } */
export function erroresPorCampo(error) {
  const data = error?.response?.data;
  if (!data || typeof data !== "object" || data.detail) return {};
  return Object.fromEntries(
    Object.entries(data).map(([campo, msgs]) => [campo, Array.isArray(msgs) ? msgs.join(" ") : String(msgs)]),
  );
}

export default api;
