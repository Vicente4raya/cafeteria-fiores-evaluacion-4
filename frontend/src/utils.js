// Precios en pesos chilenos con separador de miles: 2500 -> "$2.500"
export const clp = (n) => "$" + Math.round(n ?? 0).toLocaleString("es-CL");

export const hora = (hhmmss) => (hhmmss || "").slice(0, 5); // "10:30:00" -> "10:30"

export const ESTADOS = {
  pendiente: "Pendiente",
  en_preparacion: "En preparación",
  listo: "Listo",
  entregado: "Entregado",
  cancelado: "Cancelado",
};
