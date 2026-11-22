import React, { useState } from "react";
import { PedidoPendiente, Vehiculo } from "../types/distribucion";

interface Props {
  vehiculos: Vehiculo[];
  pedidos: PedidoPendiente[];
  onConfirmarDespacho: (vehiculoId: number, pedidosSeleccionados: string[]) => void;
}

export const PanelDespacho: React.FC<Props> = ({ vehiculos, pedidos, onConfirmarDespacho }) => {
  const [vehiculoId, setVehiculoId] = useState<number>(vehiculos[0]?.veh_id ?? 1);
  const [seleccionados, setSeleccionados] = useState<string[]>([]);

  const vehiculoActual = vehiculos.find((v) => v.veh_id === vehiculoId) ?? vehiculos[0];
  const pesoTotal = pedidos
    .filter((p) => seleccionados.includes(p.ped_sol_cod))
    .reduce((acc, p) => acc + p.peso_kg, 0);

  const porcentajeCarga = vehiculoActual ? Math.min((pesoTotal / vehiculoActual.cap_kg) * 100, 120) : 0;
  const sobrecarga = vehiculoActual ? pesoTotal > vehiculoActual.cap_kg : false;

  const colorBarra = sobrecarga
    ? "bg-red-600"
    : porcentajeCarga >= 85
      ? "bg-amber-500"
      : "bg-emerald-600";

  const togglePedido = (cod: string) => {
    setSeleccionados((prev) => (prev.includes(cod) ? prev.filter((x) => x !== cod) : [...prev, cod]));
  };

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
      <h2 className="text-lg font-bold text-slate-800 mb-3">Panel de Despacho y Control de Capacidad (RE_VehCapSob)</h2>

      <div className="mb-4">
        <label className="block text-sm font-medium text-slate-700 mb-1">Vehículo Asignado</label>
        <select
          className="w-full md:w-1/2 border border-slate-300 rounded-md px-3 py-2 text-sm"
          value={vehiculoId}
          onChange={(e) => setVehiculoId(Number(e.target.value))}
        >
          {vehiculos.map((v) => (
            <option key={v.veh_id} value={v.veh_id}>
              {v.placa} — {v.modelo} (Máx {v.cap_kg} kg / {v.cap_m3} m³)
            </option>
          ))}
        </select>
      </div>

      <div className="mb-4">
        <div className="flex justify-between text-xs font-semibold mb-1">
          <span>Carga acumulada: {pesoTotal.toFixed(2)} kg</span>
          <span>Capacidad máxima: {vehiculoActual?.cap_kg ?? 0} kg</span>
        </div>
        <div className="w-full h-3 bg-slate-200 rounded-full overflow-hidden">
          <div className={`h-full transition-all ${colorBarra}`} style={{ width: `${Math.min(porcentajeCarga, 100)}%` }} />
        </div>
        {sobrecarga && (
          <p className="text-xs text-red-600 font-semibold mt-1">
            Bloqueo RE_VehCapSob: Capacidad excedida por {(pesoTotal - vehiculoActual.cap_kg).toFixed(2)} kg.
          </p>
        )}
      </div>

      <div className="space-y-2 mb-4">
        {pedidos.map((p) => (
          <label
            key={p.ped_sol_cod}
            className="flex items-center justify-between p-3 border rounded-lg hover:bg-slate-50 cursor-pointer"
          >
            <div className="flex items-center gap-3">
              <input
                type="checkbox"
                checked={seleccionados.includes(p.ped_sol_cod)}
                onChange={() => togglePedido(p.ped_sol_cod)}
              />
              <div>
                <p className="text-sm font-semibold text-slate-800">{p.ped_sol_cod} — {p.cliente_nombre}</p>
                <p className="text-xs text-slate-500">{p.dir_destino} (UBIGEO {p.ubigeo_destino})</p>
              </div>
            </div>
            <span className="text-sm font-bold text-slate-700">{p.peso_kg} kg</span>
          </label>
        ))}
      </div>

      <button
        type="button"
        disabled={sobrecarga || seleccionados.length === 0}
        onClick={() => onConfirmarDespacho(vehiculoId, seleccionados)}
        className={`px-4 py-2 rounded-lg text-sm font-semibold text-white ${
          sobrecarga || seleccionados.length === 0
            ? "bg-slate-400 cursor-not-allowed"
            : "bg-red-900 hover:bg-red-800"
        }`}
      >
        Generar Despacho y Guía GRE (SUNAT)
      </button>
    </div>
  );
};
