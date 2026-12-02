import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCarrito } from "../context/CarritoContext";

export default function Menu() {
  const { usuario, esEncargado, logout } = useAuth();
  const { unidades } = useCarrito();
  const navigate = useNavigate();

  async function salir() {
    await logout();
    navigate("/login");
  }

  return (
    <header className="menu">
      <Link to="/" className="marca">☕ Cafetería Fiores</Link>
      {usuario && (
        <>
          <nav>
            {esEncargado ? (
              <>
                <NavLink to="/encargado/pedidos">Pedidos del día</NavLink>
                <NavLink to="/encargado/productos">Productos</NavLink>
              </>
            ) : (
              <>
                <NavLink to="/" end>Catálogo</NavLink>
                <NavLink to="/carrito">
                  Carrito <span className="contador" aria-label="unidades en el carrito">{unidades}</span>
                </NavLink>
                <NavLink to="/mis-pedidos">Mis pedidos</NavLink>
              </>
            )}
          </nav>
          <div className="sesion">
            <span>
              {usuario.first_name || usuario.username} · <span className={`rol ${usuario.rol}`}>{usuario.rol}</span>
            </span>
            <button className="sec" onClick={salir}>Cerrar sesión</button>
          </div>
        </>
      )}
    </header>
  );
}
