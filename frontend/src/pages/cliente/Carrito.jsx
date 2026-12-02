import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api, { erroresPorCampo, mensajeError } from "../../api/cliente";
import { ErrorCampo, MensajeError } from "../../components/Estado";
import { MAX_UNIDADES, useCarrito } from "../../context/CarritoContext";
import { clp } from "../../utils";

// Hora sugerida: ahora + 30 minutos, redondeada a múltiplos de 5
function horaSugerida() {
  const d = new Date(Date.now() + 30 * 60000);
  d.setMinutes(Math.ceil(d.getMinutes() / 5) * 5);
  return d.toTimeString().slice(0, 5);
}

export default function Carrito() {
  const { items, unidades, total, cambiar, quitar, vaciar } = useCarrito();
  const navigate = useNavigate();
  const [horaRetiro, setHoraRetiro] = useState(horaSugerida);
  const [observacion, setObservacion] = useState("");
  const [errores, setErrores] = useState({});
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function confirmar() {
    setError("");
    setErrores({});
    setEnviando(true);
    try {
      const { data } = await api.post("/pedidos/", {
        hora_retiro: horaRetiro,
        observacion,
        items: items.map((i) => ({ producto: i.id, cantidad: i.cantidad })),
      });
      vaciar();
      navigate("/mis-pedidos", { state: { creado: data.id } });
    } catch (e) {
      // Las reglas (hora, máximo de unidades, stock) las valida la API; aquí se muestran sus errores
      setErrores(erroresPorCampo(e));
      setError(mensajeError(e));
    } finally {
      setEnviando(false);
    }
  }

  if (items.length === 0) {
    return (
      <section className="tarjeta centro">
        <h1>Tu carrito está vacío</h1>
        <Link to="/">Ir al catálogo</Link>
      </section>
    );
  }

  return (
    <section>
      <h1>Carrito</h1>
      <table className="tabla">
        <thead><tr><th>Producto</th><th>Precio</th><th>Cantidad</th><th>Subtotal</th><th></th></tr></thead>
        <tbody>
          {items.map((i) => (
            <tr key={i.id}>
              <td>{i.nombre} <span className="codigo">{i.codigo}</span></td>
              <td>{clp(i.precio)}</td>
              <td>
                <input className="cantidad" type="number" min="1" max={i.stock} value={i.cantidad}
                  onChange={(e) => cambiar(i.id, Number(e.target.value))} />
              </td>
              <td>{clp(i.precio * i.cantidad)}</td>
              <td><button className="peligro" onClick={() => quitar(i.id)}>Quitar</button></td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="total">Total: {clp(total)}</p>
      {unidades > MAX_UNIDADES && (
        <p className="estado-op aviso">Tienes {unidades} unidades; el máximo por pedido es {MAX_UNIDADES}.</p>
      )}

      <div className="tarjeta formulario">
        <h2>Confirmar pedido</h2>
        <label>
          Hora de retiro (08:00 a 18:00, con al menos 20 minutos de anticipación)
          <input type="time" value={horaRetiro} onChange={(e) => setHoraRetiro(e.target.value)} />
          <ErrorCampo errores={errores} campo="hora_retiro" />
        </label>
        <label>
          Observación (opcional)
          <input maxLength={200} placeholder="Ej: sin azúcar" value={observacion}
            onChange={(e) => setObservacion(e.target.value)} />
          <ErrorCampo errores={errores} campo="observacion" />
        </label>
        <MensajeError>{error}</MensajeError>
        <button disabled={enviando} onClick={confirmar}>{enviando ? "Enviando pedido…" : `Confirmar pedido (${clp(total)})`}</button>
      </div>
    </section>
  );
}
