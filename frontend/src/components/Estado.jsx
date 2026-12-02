// Componentes pequeños para mostrar el estado de cada operación (RF-06)

export function Cargando({ texto = "Cargando…" }) {
  return <p className="estado-op cargando" role="status">{texto}</p>;
}

export function MensajeError({ children }) {
  if (!children) return null;
  return <p className="estado-op error" role="alert">{children}</p>;
}

export function MensajeExito({ children }) {
  if (!children) return null;
  return <p className="estado-op exito" role="status">{children}</p>;
}

/** Error de validación que devolvió la API para un campo, mostrado debajo del input. */
export function ErrorCampo({ errores, campo }) {
  if (!errores?.[campo]) return null;
  return <small className="error-campo">{errores[campo]}</small>;
}
