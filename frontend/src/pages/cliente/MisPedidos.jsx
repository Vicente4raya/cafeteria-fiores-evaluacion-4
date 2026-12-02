import { useCallback, useEffect, useState } from "react";
import { useLocation } from "react-router-dom";
import api, { mensajeError } from "../../api/cliente";
import { Cargando, MensajeError, MensajeExito } from "../../components/Estado";
import Paginacion from "../../components/Paginacion";
import { clp, ESTADOS, hora } from "../../utils";

export default function MisPedidos() {
  const location = useLocation();
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState(null);
  const [error, setError] = useState("");
  const [exito, setExito] = useState(location.state?.creado ? `¡Pedido #${location.state.creado} creado!` : "");
  const [cancelando, setCancelando] = useState(null);

  const cargar = useCallback(() => {
    api.get("/pedidos/", { params: { page: pagina } })
      .then(({ data }) => setDatos(data))
      .catch((e) => setError(mensajeError(e)));
  }, [pagina]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  async function cancelar(p) {
    if (!window.confirm(`¿Cancelar el pedido #${p.id}?`)) return;
    setCancelando(p.id);
    setError("");
    try {
      const { data } = await api.post(`/pedidos/${p.id}/cancelar/`);
      // Se reemplaza el pedido con la respuesta de la API para que el cambio se vea al instante
      setDatos((d) => ({ ...d, results: d.results.map((x) => (x.id === data.id ? data : x)) }));
      setExito(`Pedido #${p.id} cancelado. El stock fue repuesto.`);
    } catch (e) {
      setError(mensajeError(e));
    } finally {
      setCancelando(null);
    }
  }

  return (
    <section>
      <h1>Mis pedidos</h1>
      <MensajeExito>{exito}</MensajeExito>
      <MensajeError>{error}</MensajeError>
      {!datos ? (
        <Cargando texto="Cargando pedidos…" />
      ) : datos.results.length === 0 ? (
        <p className="centro">Todavía no tienes pedidos.</p>
      ) : (
        <div className="lista-pedidos">
          {datos.results.map((p) => (
            <article key={p.id} className="tarjeta pedido">
              <header>
                <b>Pedido #{p.id}</b>
                <span className={`estado ${p.estado}`}>{ESTADOS[p.estado]}</span>
              </header>
              <p className="muted">{p.fecha} · retiro {hora(p.hora_retiro)}{p.observacion && ` · "${p.observacion}"`}</p>
              <ul>
                {p.detalles.map((d) => <li key={d.id}>{d.cantidad} × {d.producto_nombre} — {clp(d.subtotal)}</li>)}
              </ul>
              <footer>
                <b>Total {clp(p.total)}</b>
                {p.estado === "pendiente" && (
                  <button className="peligro" disabled={cancelando === p.id} onClick={() => cancelar(p)}>
                    {cancelando === p.id ? "Cancelando…" : "Cancelar"}
                  </button>
                )}
              </footer>
            </article>
          ))}
        </div>
      )}
      {datos && <Paginacion pagina={pagina} total={datos.count} onCambiar={setPagina} />}
    </section>
  );
}
