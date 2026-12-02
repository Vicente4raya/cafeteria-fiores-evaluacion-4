import { useCallback, useEffect, useState } from "react";
import api, { erroresPorCampo, mensajeError } from "../../api/cliente";
import { Cargando, ErrorCampo, MensajeError, MensajeExito } from "../../components/Estado";
import Paginacion from "../../components/Paginacion";
import { clp } from "../../utils";

const VACIO = { codigo: "", nombre: "", descripcion: "", precio: "", stock: 0, disponible: true, categoria: "" };

export default function Productos() {
  const [categorias, setCategorias] = useState([]);
  const [datos, setDatos] = useState(null);
  const [pagina, setPagina] = useState(1);
  const [buscar, setBuscar] = useState("");
  const [form, setForm] = useState(VACIO);
  const [editando, setEditando] = useState(null); // id del producto en edición
  const [errores, setErrores] = useState({}); // errores por campo devueltos por la API
  const [error, setError] = useState("");
  const [exito, setExito] = useState("");
  const [guardando, setGuardando] = useState(false);
  const [borrando, setBorrando] = useState(null);

  const cargar = useCallback(() => {
    api.get("/productos/", { params: { page: pagina, buscar } })
      .then(({ data }) => setDatos(data))
      .catch((e) => setError(mensajeError(e)));
  }, [pagina, buscar]);

  useEffect(() => {
    const t = setTimeout(cargar, 300);
    return () => clearTimeout(t);
  }, [cargar]);

  useEffect(() => {
    api.get("/categorias/", { params: { page_size: 100 } }).then(({ data }) => setCategorias(data.results));
  }, []);

  function avisar(texto) {
    setExito(texto);
    setTimeout(() => setExito(""), 3000);
  }

  function cambiar(e) {
    const { name, value, type, checked } = e.target;
    setForm({ ...form, [name]: type === "checkbox" ? checked : value });
  }

  function limpiar() {
    setForm(VACIO);
    setEditando(null);
    setErrores({});
    setError("");
  }

  async function guardar(e) {
    e.preventDefault();
    setErrores({});
    setError("");
    setGuardando(true);
    // Se envía tal cual: las validaciones las hace la API y sus errores se muestran bajo cada campo
    const cuerpo = { ...form, categoria: form.categoria || null };
    try {
      if (editando) {
        await api.put(`/productos/${editando}/`, cuerpo);
        avisar("Producto actualizado.");
      } else {
        await api.post("/productos/", cuerpo);
        avisar("Producto creado.");
      }
      limpiar();
      cargar();
    } catch (err) {
      setErrores(erroresPorCampo(err));
      setError(err.response?.status === 400 ? "Revisa los campos marcados." : mensajeError(err));
    } finally {
      setGuardando(false);
    }
  }

  function editar(p) {
    setEditando(p.id);
    setErrores({});
    setForm({
      codigo: p.codigo, nombre: p.nombre, descripcion: p.descripcion, precio: p.precio,
      stock: p.stock, disponible: p.disponible, categoria: p.categoria,
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function eliminar(p) {
    if (!window.confirm(`¿Eliminar ${p.codigo} ${p.nombre}? Esta acción no se puede deshacer.`)) return;
    setBorrando(p.id);
    setError("");
    try {
      await api.delete(`/productos/${p.id}/`);
      avisar(`${p.nombre} eliminado.`);
      cargar();
    } catch (err) {
      setError(mensajeError(err)); // 409: "figura en uno o más pedidos"
    } finally {
      setBorrando(null);
    }
  }

  return (
    <section>
      <h1>Gestión de productos</h1>

      <form className="tarjeta formulario" onSubmit={guardar} noValidate>
        <h2>{editando ? `Editar producto` : "Nuevo producto"}</h2>
        <div className="fila">
          <label>
            Código
            <input name="codigo" placeholder="CAF-000" value={form.codigo} onChange={cambiar} />
            <ErrorCampo errores={errores} campo="codigo" />
          </label>
          <label className="ancho">
            Nombre
            <input name="nombre" value={form.nombre} onChange={cambiar} />
            <ErrorCampo errores={errores} campo="nombre" />
          </label>
        </div>
        <label>
          Descripción
          <input name="descripcion" value={form.descripcion} onChange={cambiar} />
          <ErrorCampo errores={errores} campo="descripcion" />
        </label>
        <div className="fila">
          <label>
            Precio
            <input name="precio" type="number" value={form.precio} onChange={cambiar} />
            <ErrorCampo errores={errores} campo="precio" />
          </label>
          <label>
            Stock
            <input name="stock" type="number" value={form.stock} onChange={cambiar} />
            <ErrorCampo errores={errores} campo="stock" />
          </label>
          <label>
            Categoría
            <select name="categoria" value={form.categoria} onChange={cambiar}>
              <option value="">Selecciona…</option>
              {categorias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
            </select>
            <ErrorCampo errores={errores} campo="categoria" />
          </label>
        </div>
        <label className="check">
          <input name="disponible" type="checkbox" checked={form.disponible} onChange={cambiar} /> Disponible para la venta
        </label>
        <MensajeError>{error}</MensajeError>
        <div className="fila botones">
          <button disabled={guardando}>{guardando ? "Guardando…" : editando ? "Guardar cambios" : "Crear producto"}</button>
          {editando && <button type="button" className="sec" onClick={limpiar}>Cancelar edición</button>}
        </div>
      </form>

      <MensajeExito>{exito}</MensajeExito>
      <input type="search" className="buscador" placeholder="Buscar por nombre o código…" value={buscar}
        onChange={(e) => { setBuscar(e.target.value); setPagina(1); }} />

      {!datos ? (
        <Cargando texto="Cargando productos…" />
      ) : (
        <div className="tabla-scroll">
          <table className="tabla">
            <thead>
              <tr><th>Código</th><th>Nombre</th><th>Categoría</th><th>Precio</th><th>Stock</th><th>Disponible</th><th></th></tr>
            </thead>
            <tbody>
              {datos.results.map((p) => (
                <tr key={p.id} className={editando === p.id ? "editando" : ""}>
                  <td className="codigo">{p.codigo}</td>
                  <td>{p.nombre}</td>
                  <td>{p.categoria_nombre}</td>
                  <td>{clp(p.precio)}</td>
                  <td>{p.agotado ? <span className="chip rojo">Agotado</span> : p.stock}</td>
                  <td>{p.disponible ? "Sí" : "No"}</td>
                  <td className="acciones">
                    <button className="sec" onClick={() => editar(p)}>Editar</button>
                    <button className="peligro" disabled={borrando === p.id} onClick={() => eliminar(p)}>
                      {borrando === p.id ? "Eliminando…" : "Eliminar"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {datos && <Paginacion pagina={pagina} total={datos.count} onCambiar={setPagina} />}
    </section>
  );
}
