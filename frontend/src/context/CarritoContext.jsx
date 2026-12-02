import { createContext, useContext, useEffect, useState } from "react";

export const MAX_UNIDADES = 10; // misma regla que la API (la API es la que manda)

const CarritoContext = createContext(null);

function leer() {
  try {
    return JSON.parse(localStorage.getItem("carrito")) || [];
  } catch {
    return [];
  }
}

export function CarritoProvider({ children }) {
  const [items, setItems] = useState(leer); // [{ id, codigo, nombre, precio, stock, cantidad }]

  useEffect(() => {
    localStorage.setItem("carrito", JSON.stringify(items));
  }, [items]);

  const unidades = items.reduce((s, i) => s + i.cantidad, 0);
  const total = items.reduce((s, i) => s + i.precio * i.cantidad, 0);

  function agregar(p) {
    setItems((actual) => {
      const existe = actual.find((i) => i.id === p.id);
      if (existe) {
        return actual.map((i) => (i.id === p.id ? { ...i, cantidad: Math.min(i.cantidad + 1, p.stock) } : i));
      }
      return [...actual, { id: p.id, codigo: p.codigo, nombre: p.nombre, precio: p.precio, stock: p.stock, cantidad: 1 }];
    });
  }

  function cambiar(id, cantidad) {
    setItems((actual) =>
      actual.map((i) => (i.id === id ? { ...i, cantidad: Math.max(1, Math.min(cantidad || 1, i.stock)) } : i)),
    );
  }

  const quitar = (id) => setItems((actual) => actual.filter((i) => i.id !== id));
  const vaciar = () => setItems([]);

  return (
    <CarritoContext.Provider value={{ items, unidades, total, agregar, cambiar, quitar, vaciar }}>
      {children}
    </CarritoContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export const useCarrito = () => useContext(CarritoContext);
