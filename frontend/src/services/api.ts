const API_BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8004/api/v1";

export async function consultarEstadoDespacho(desId: number) {
  const resp = await fetch(`${API_BASE}/despachos/${desId}/estado`);
  if (!resp.ok) {
    throw new Error(`Error al consultar despacho ${desId}: ${resp.status}`);
  }
  return resp.json();
}
