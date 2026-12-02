import { Link, Navigate, Route, Routes } from "react-router-dom";
import Menu from "./components/Menu";
import RutaProtegida from "./components/RutaProtegida";
import { useAuth } from "./context/AuthContext";
import Carrito from "./pages/cliente/Carrito";
import Catalogo from "./pages/cliente/Catalogo";
import MisPedidos from "./pages/cliente/MisPedidos";
import PedidosDia from "./pages/encargado/PedidosDia";
import Productos from "./pages/encargado/Productos";
import Login from "./pages/Login";

function Inicio() {
  const { esEncargado } = useAuth();
  return esEncargado ? <Navigate to="/encargado/pedidos" replace /> : <Catalogo />;
}

export default function App() {
  return (
    <>
      <Menu />
      <main>
        <Routes>
          <Route path="/login" element={<Login />} />

          {/* Cliente */}
          <Route path="/" element={<RutaProtegida><Inicio /></RutaProtegida>} />
          <Route path="/carrito" element={<RutaProtegida rol="cliente"><Carrito /></RutaProtegida>} />
          <Route path="/mis-pedidos" element={<RutaProtegida rol="cliente"><MisPedidos /></RutaProtegida>} />

          {/* Encargado: un cliente que entra aquí ve "Acceso denegado" */}
          <Route path="/encargado/productos" element={<RutaProtegida rol="encargado"><Productos /></RutaProtegida>} />
          <Route path="/encargado/pedidos" element={<RutaProtegida rol="encargado"><PedidosDia /></RutaProtegida>} />

          <Route path="*" element={<section className="tarjeta centro"><h1>Página no encontrada</h1><Link to="/">Volver al inicio</Link></section>} />
        </Routes>
      </main>
    </>
  );
}
