import { Link, Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { Cargando } from "./Estado";

/**
 * RF-05: rutas protegidas.
 *  - Sin sesión -> se envía a /login (y luego vuelve a la página pedida).
 *  - Con sesión pero rol equivocado -> mensaje "Acceso denegado".
 */
export default function RutaProtegida({ rol, children }) {
  const { usuario, cargando } = useAuth();
  const location = useLocation();

  if (cargando) return <Cargando texto="Recuperando sesión…" />;
  if (!usuario) return <Navigate to="/login" replace state={{ desde: location.pathname }} />;
  if (rol && usuario.rol !== rol) {
    return (
      <section className="tarjeta centro">
        <h1>Acceso denegado</h1>
        <p>Esta sección es solo para el {rol}. Tu rol es <b>{usuario.rol}</b>.</p>
        <Link to="/">Volver al inicio</Link>
      </section>
    );
  }
  return children;
}
