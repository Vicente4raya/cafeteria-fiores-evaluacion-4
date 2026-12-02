import { useCallback, useEffect, useState } from "react";
import api, { mensajeError } from "../../api/cliente";
import { Cargando, MensajeError, MensajeExito } from "../../components/Estado";
import Paginacion from "../../components/Paginacion";
import { clp, ESTADOS, hora } from "../../utils";

export default function PedidosDia() {
  const [estado, setEstado] = useState("");
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const [exito, setExito] = useState("");
  const [avanzando, setAvanzando] = useState(null);

  const cargar = useCallback(() => {
    setCargando(true);
    api.get("/pedidos/", { params: { page: pagina, ...(estado && { estado }) } })
      .then(({ data }) => {
        setDatos(data);
        setError("");
      })
      .catch((e) => setError(mensajeError(e)))
      .finally(() => setCargando(false));
  }, [estado, pagina]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  async function avanzar(p) {
    setAvanzando(p.id);
    setError("");
    try {
      const { data } = await api.post(`/pedidos/${p.id}/avanzar/`);
      setExito(`Pedido #${p.id} pasó a "${ESTADOS[data.estado]}".`);
      setTimeout(() => setExito(""), 2500);
      cargar();
    } catch (e) {
      setError(mensajeError(e));
    } finally {
      setAvanzando(null);
    }
  }

  return (
    <section>
      <h1>Pedidos del día</h1>
      <div className="filtros">
        <select value={estado} onChange={(e) => { setEstado(e.target.value); setPagina(1); }}>
          <option value="">Todos los estados</option>
          {Object.entries(ESTADOS).map(([v, t]) => <option key={v} value={v}>{t}</option>)}
        </select>
        <button className="sec" onClick={cargar}>Actualizar</button>
      </div>
      <MensajeExito>{exito}</MensajeExito>
      <MensajeError>{error}</MensajeError>

      {cargando && !datos ? (
        <Cargando texto="Cargando pedidos…" />
      ) : datos?.results.length === 0 ? (
        <p className="centro">No hay pedidos {estado && `en estado "${ESTADOS[estado]}"`} hoy.</p>
      ) : (
        <div className="lista-pedidos">
          {datos?.results.map((p) => (
            <article key={p.id} className="tarjeta pedido">
              <header>
                <b>#{p.id} · retiro {hora(p.hora_retiro)}</b>
                <span className={`estado ${p.estado}`}>{ESTADOS[p.estado]}</span>
              </header>
              <p className="muted">Cliente: {p.cliente}{p.observacion && ` · "${p.observacion}"`}</p>
              <ul>
                {p.detalles.map((d) => <li key={d.id}>{d.cantidad} × {d.producto_nombre}</li>)}
              </ul>
              <footer>
                <b>{clp(p.total)}</b>
                {p.siguiente_estado && (
                  <button disabled={avanzando === p.id} onClick={() => avanzar(p)}>
                    {avanzando === p.id ? "Actualizando…" : `Pasar a ${ESTADOS[p.siguiente_estado]}`}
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
