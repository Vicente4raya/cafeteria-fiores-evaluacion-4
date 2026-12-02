import { useEffect, useState } from "react";
import api, { mensajeError } from "../../api/cliente";
import { Cargando, MensajeError, MensajeExito } from "../../components/Estado";
import Paginacion from "../../components/Paginacion";
import { MAX_UNIDADES, useCarrito } from "../../context/CarritoContext";
import { clp } from "../../utils";

export default function Catalogo() {
  const { items, unidades, agregar } = useCarrito();
  const [categorias, setCategorias] = useState([]);
  const [buscar, setBuscar] = useState("");
  const [categoria, setCategoria] = useState("");
  const [pagina, setPagina] = useState(1);
  const [datos, setDatos] = useState({ results: [], count: 0 });
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const [exito, setExito] = useState("");

  useEffect(() => {
    api.get("/categorias/", { params: { page_size: 100 } })
      .then(({ data }) => setCategorias(data.results))
      .catch(() => {});
  }, []);

  useEffect(() => {
    // Se espera un poco antes de buscar para no llamar a la API en cada tecla
    const t = setTimeout(() => {
      setCargando(true);
      api.get("/productos/", { params: { buscar, categoria, page: pagina } })
        .then(({ data }) => {
          setDatos(data);
          setError("");
        })
        .catch((e) => setError(mensajeError(e)))
        .finally(() => setCargando(false));
    }, 300);
    return () => clearTimeout(t);
  }, [buscar, categoria, pagina]);

  function alCarrito(p) {
    const enCarrito = items.find((i) => i.id === p.id)?.cantidad ?? 0;
    if (unidades >= MAX_UNIDADES) return setError(`Máximo ${MAX_UNIDADES} unidades por pedido.`);
    if (enCarrito >= p.stock) return setError(`No hay más stock de ${p.nombre}.`);
    agregar(p);
    setError("");
    setExito(`${p.nombre} agregado al carrito.`);
    setTimeout(() => setExito(""), 1800);
  }

  return (
    <section>
      <h1>Catálogo</h1>
      <div className="filtros">
        <input type="search" placeholder="Buscar por nombre o código (CAF-001)…" value={buscar}
          onChange={(e) => { setBuscar(e.target.value); setPagina(1); }} />
        <select value={categoria} onChange={(e) => { setCategoria(e.target.value); setPagina(1); }}>
          <option value="">Todas las categorías</option>
          {categorias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
        </select>
      </div>

      <MensajeExito>{exito}</MensajeExito>
      <MensajeError>{error}</MensajeError>

      {cargando ? (
        <Cargando texto="Cargando productos…" />
      ) : datos.results.length === 0 ? (
        <p className="centro">No se encontraron productos.</p>
      ) : (
        <div className="grilla">
          {datos.results.map((p) => {
            const sinVenta = p.agotado || !p.disponible;
            return (
              <article key={p.id} className={`tarjeta producto ${sinVenta ? "apagado" : ""}`}>
                <div className="fila-chips">
                  <span className="chip">{p.categoria_nombre}</span>
                  {p.agotado && <span className="chip rojo">Agotado</span>}
                  {!p.disponible && <span className="chip gris">No disponible</span>}
                </div>
                <h3>{p.nombre}</h3>
                <p className="codigo">{p.codigo}</p>
                <p className="precio">{clp(p.precio)}</p>
                {/* RF-06: los productos agotados o no disponibles no tienen botón de agregar */}
                {!sinVenta && <button onClick={() => alCarrito(p)}>Agregar al carrito</button>}
              </article>
            );
          })}
        </div>
      )}
      <Paginacion pagina={pagina} total={datos.count} onCambiar={setPagina} />
    </section>
  );
}
