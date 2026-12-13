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

  const porcentajeCarga = vehiculoActual ? Math.min((pesoTotal / vehiculoActual.cap_kg) * 100, 100) : 0;
  const sobrecarga = vehiculoActual ? pesoTotal > vehiculoActual.cap_kg : false;

  const togglePedido = (cod: string) => {
    setSeleccionados((prev) => (prev.includes(cod) ? prev.filter((x) => x !== cod) : [...prev, cod]));
  };

  return (
    <div className="panel">
      <h2 className="panel-title">Asignación de Despacho y Control de Carga (RE_VehCapSob)</h2>

      <div style={{ marginBottom: "16px" }}>
        <label className="field-label">Vehículo Asignado</label>
        <select
          className="select-bw mono"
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

      <div style={{ marginBottom: "16px" }}>
        <div className="progress-meta mono">
          <span>CARGA: {pesoTotal.toFixed(2)} KG</span>
          <span>LÍMITE: {vehiculoActual?.cap_kg ?? 0} KG</span>
        </div>
        <div className="progress-track">
          <div
            className={`progress-fill ${sobrecarga ? "overload" : ""}`}
            style={{ width: `${porcentajeCarga}%` }}
          />
        </div>
        {sobrecarga && (
          <p className="alert-overload mono">
            [BLOQUEO RE_VehCapSob] CAPACIDAD EXCEDIDA POR {(pesoTotal - vehiculoActual.cap_kg).toFixed(2)} KG
          </p>
        )}
      </div>

      <div className="order-list">
        {pedidos.map((p) => {
          const isSelected = seleccionados.includes(p.ped_sol_cod);
          return (
            <label
              key={p.ped_sol_cod}
              className={`order-item ${isSelected ? "selected" : ""}`}
            >
              <div className="order-left">
                <input
                  type="checkbox"
                  checked={isSelected}
                  onChange={() => togglePedido(p.ped_sol_cod)}
                />
                <div>
                  <p className="order-code mono">{p.ped_sol_cod} — {p.cliente_nombre}</p>
                  <p className="order-addr">{p.dir_destino} · UBIGEO {p.ubigeo_destino}</p>
                </div>
              </div>
              <span className="order-weight mono">{p.peso_kg} kg</span>
            </label>
          );
        })}
      </div>

      <button
        type="button"
        disabled={sobrecarga || seleccionados.length === 0}
        onClick={() => onConfirmarDespacho(vehiculoId, seleccionados)}
        className="btn-bw"
      >
        Generar Despacho y Guía GRE (SUNAT)
      </button>
    </div>
  );
};
