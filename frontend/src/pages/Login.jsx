import { useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { mensajeError } from "../api/cliente";
import { MensajeError } from "../components/Estado";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { usuario, login, aviso } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [form, setForm] = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);

  if (usuario) return <Navigate to={usuario.rol === "encargado" ? "/encargado/pedidos" : "/"} replace />;

  async function enviar(e) {
    e.preventDefault();
    setError("");
    if (!form.username.trim() || !form.password) return setError("Ingresa tu usuario y contraseña.");
    setEnviando(true);
    try {
      const yo = await login(form.username.trim(), form.password);
      const inicio = yo.rol === "encargado" ? "/encargado/pedidos" : "/";
      navigate(location.state?.desde || inicio, { replace: true });
    } catch (err) {
      // RF-05: mensaje si las credenciales son incorrectas (la API responde 401)
      setError(err.response?.status === 401 ? "Usuario o contraseña incorrectos." : mensajeError(err));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <form className="tarjeta formulario angosto" onSubmit={enviar} noValidate>
      <h1>Iniciar sesión</h1>
      {aviso && <p className="estado-op aviso">{aviso}</p>}
      <MensajeError>{error}</MensajeError>
      <label>
        Usuario
        <input autoFocus autoComplete="username" value={form.username}
          onChange={(e) => setForm({ ...form, username: e.target.value })} />
      </label>
      <label>
        Contraseña
        <input type="password" autoComplete="current-password" value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })} />
      </label>
      <button disabled={enviando}>{enviando ? "Ingresando…" : "Ingresar"}</button>
    </form>
  );
}
