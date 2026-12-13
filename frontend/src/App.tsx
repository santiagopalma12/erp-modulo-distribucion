import React, { useState } from "react";
import { IndicadoresPanel } from "./components/IndicadoresPanel";
import { ModalIncidenciaPod } from "./components/ModalIncidenciaPod";
import { PanelDespacho } from "./components/PanelDespacho";
import { IndicadoresTribu, PedidoPendiente, Vehiculo } from "./types/distribucion";

const VEHICULOS_INICIALES: Vehiculo[] = [
  { veh_id: 1, placa: "V1A-842", modelo: "Hyundai H100", cap_kg: 800, cap_m3: 5.5, estado: "DISPONIBLE" },
  { veh_id: 2, placa: "V2B-915", modelo: "Isuzu NPR", cap_kg: 3500, cap_m3: 18.0, estado: "DISPONIBLE" },
];

const PEDIDOS_INICIALES: PedidoPendiente[] = [
  {
    ped_sol_cod: "PED-2026-0001",
    cliente_nombre: "María Fernanda Quispe Mamani",
    dir_destino: "Av. Ejército 712, Cayma",
    ubigeo_destino: "040103",
    peso_kg: 425,
    volumen_m3: 1.25,
    comprobante_ref: "F001-00004521",
  },
  {
    ped_sol_cod: "PED-2026-0002",
    cliente_nombre: "Constructora Sur Andino S.A.C.",
    dir_destino: "Calle Santa Catalina 214, Cercado",
    ubigeo_destino: "040101",
    peso_kg: 1500,
    volumen_m3: 2.4,
    comprobante_ref: "F001-00004522",
  },
];

export function App() {
  const [indicadores, setIndicadores] = useState<IndicadoresTribu>({
    emitidos: 100,
    pagados: 80,
    enDespacho: 75,
    completados: 70,
    incidencias: 3,
    fallidos: 2,
  });
  const [mensaje, setMensaje] = useState<string>("");

  const handleConfirmar = (vehiculoId: number, pedidosSeleccionados: string[]) => {
    setIndicadores((prev) => ({ ...prev, enDespacho: prev.enDespacho + pedidosSeleccionados.length }));
    setMensaje(
      `[OK] Despacho programado en vehículo #${vehiculoId} para ${pedidosSeleccionados.join(", ")} · GRE T001 emitida (CDR 0).`
    );
  };

  const handlePod = (dni: string, nombre: string) => {
    setIndicadores((prev) => ({ ...prev, completados: prev.completados + 1 }));
    setMensaje(`[POD SELLADO] Entrega conforme registrada para ${nombre} (DNI ${dni}). Evento ENTREGA_CONFORME emitido.`);
  };

  const handleIncidencia = (motivo: string) => {
    setIndicadores((prev) => ({ ...prev, incidencias: prev.incidencias + 1 }));
    setMensaje(`[INCIDENCIA] Reporte registrado (${motivo}). Evento INCIDENCIA_REINTENTO enviado a Ventas.`);
  };

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <h1 className="app-title">ERP UNSA · Distribución y Despacho</h1>
          <p className="app-subtitle">Tribu 2 (Ingresos) · Equipo 4 — Control Logístico y Trazabilidad SUNAT</p>
        </div>
        <span className="badge-mono mono">MODULO I4 · GRE UBL 2.1</span>
      </header>

      <IndicadoresPanel indicadores={indicadores} />

      {mensaje && <div className="banner-status mono">{mensaje}</div>}

      <div className="main-grid">
        <PanelDespacho
          vehiculos={VEHICULOS_INICIALES}
          pedidos={PEDIDOS_INICIALES}
          onConfirmarDespacho={handleConfirmar}
        />
        <ModalIncidenciaPod
          desCodigo="DES-2026-0001"
          onRegistrarPod={handlePod}
          onRegistrarIncidencia={handleIncidencia}
        />
      </div>
    </div>
  );
}

export default App;
