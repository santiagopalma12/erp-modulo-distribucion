import React, { useState } from "react";

interface Props {
  desCodigo: string;
  onRegistrarPod: (dni: string, nombre: string) => void;
  onRegistrarIncidencia: (motivo: string) => void;
}

export const ModalIncidenciaPod: React.FC<Props> = ({
  desCodigo,
  onRegistrarPod,
  onRegistrarIncidencia,
}) => {
  const [modo, setModo] = useState<"POD" | "INCIDENCIA">("POD");
  const [dni, setDni] = useState("");
  const [nombre, setNombre] = useState("");
  const [motivo, setMotivo] = useState("CLIENTE_AUSENTE");

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5 mt-5">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-base font-bold text-slate-800">Cierre en Ruta — {desCodigo}</h3>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => setModo("POD")}
            className={`px-3 py-1 rounded text-xs font-semibold ${
              modo === "POD" ? "bg-emerald-700 text-white" : "bg-slate-200 text-slate-700"
            }`}
          >
            Entrega Conforme (POD)
          </button>
          <button
            type="button"
            onClick={() => setModo("INCIDENCIA")}
            className={`px-3 py-1 rounded text-xs font-semibold ${
              modo === "INCIDENCIA" ? "bg-amber-600 text-white" : "bg-slate-200 text-slate-700"
            }`}
          >
            Reportar Incidencia
          </button>
        </div>
      </div>

      {modo === "POD" ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <input
            type="text"
            maxLength={8}
            placeholder="DNI del receptor (8 dígitos)"
            value={dni}
            onChange={(e) => setDni(e.target.value)}
            className="border border-slate-300 rounded-md px-3 py-2 text-sm"
          />
          <input
            type="text"
            placeholder="Nombres completos del receptor"
            value={nombre}
            onChange={(e) => setNombre(e.target.value)}
            className="border border-slate-300 rounded-md px-3 py-2 text-sm"
          />
          <button
            type="button"
            disabled={dni.length !== 8 || !nombre.trim()}
            onClick={() => onRegistrarPod(dni, nombre)}
            className="md:col-span-2 bg-emerald-700 hover:bg-emerald-800 disabled:bg-slate-400 text-white py-2 rounded-lg text-sm font-semibold"
          >
            Sellar Prueba de Entrega Inmutable (RE_PodTriada)
          </button>
        </div>
      ) : (
        <div className="flex flex-col gap-3">
          <select
            value={motivo}
            onChange={(e) => setMotivo(e.target.value)}
            className="border border-slate-300 rounded-md px-3 py-2 text-sm"
          >
            <option value="CLIENTE_AUSENTE">Cliente ausente en domicilio</option>
            <option value="DIRECCION_ERRONEA">Dirección no encontrada</option>
            <option value="PAQUETE_DANADO">Rechazo por empaque dañado</option>
          </select>
          <button
            type="button"
            onClick={() => onRegistrarIncidencia(motivo)}
            className="bg-amber-600 hover:bg-amber-700 text-white py-2 rounded-lg text-sm font-semibold"
          >
            Registrar Incidencia (Máx 2 reintentos - RE_IncRepMax)
          </button>
        </div>
      )}
    </div>
  );
};
