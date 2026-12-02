import { createContext, useContext, useEffect, useState } from "react";
import api, { alExpirarSesion, tokens } from "../api/cliente";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null); // { id, username, first_name, rol, ... }
  const [cargando, setCargando] = useState(() => Boolean(tokens.refresh())); // restaurando sesión
  const [aviso, setAviso] = useState("");

  useEffect(() => {
    // Si la renovación del token falla, se cierra la sesión y RutaProtegida envía al login
    alExpirarSesion(() => {
      setUsuario(null);
      setAviso("Tu sesión expiró. Inicia sesión nuevamente.");
    });
    // Al abrir o recargar la app: si hay tokens guardados se recupera el usuario con /api/me/
    if (!tokens.refresh()) return;
    api
      .get("/me/")
      .then(({ data }) => setUsuario(data))
      .catch(() => tokens.borrar())
      .finally(() => setCargando(false));
  }, []);

  async function login(username, password) {
    const { data } = await api.post("/auth/login/", { username, password });
    tokens.guardar(data);
    const { data: yo } = await api.get("/me/");
    setUsuario(yo);
    setAviso("");
    return yo;
  }

  async function logout() {
    try {
      await api.post("/auth/logout/", { refresh: tokens.refresh() });
    } catch {
      // aunque falle en el servidor, la sesión se cierra en el navegador
    }
    tokens.borrar();
    localStorage.removeItem("carrito");
    setUsuario(null);
  }

  const esEncargado = usuario?.rol === "encargado";

  return (
    <AuthContext.Provider value={{ usuario, esEncargado, cargando, aviso, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export const useAuth = () => useContext(AuthContext);
