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
    <div className="panel">
      <h3 className="panel-title">Cierre en Ruta — {desCodigo}</h3>

      <div className="tab-row">
        <button
          type="button"
          onClick={() => setModo("POD")}
          className={`tab-btn ${modo === "POD" ? "active" : ""}`}
        >
          Entrega Conforme (POD)
        </button>
        <button
          type="button"
          onClick={() => setModo("INCIDENCIA")}
          className={`tab-btn ${modo === "INCIDENCIA" ? "active" : ""}`}
        >
          Incidencia
        </button>
      </div>

      {modo === "POD" ? (
        <div className="stack-sm">
          <div>
            <label className="field-label">DNI Receptor (8 dígitos)</label>
            <input
              type="text"
              maxLength={8}
              placeholder="72458910"
              value={dni}
              onChange={(e) => setDni(e.target.value)}
              className="input-bw mono"
            />
          </div>
          <div>
            <label className="field-label">Nombre Completo</label>
            <input
              type="text"
              placeholder="María Fernanda Quispe"
              value={nombre}
              onChange={(e) => setNombre(e.target.value)}
              className="input-bw"
            />
          </div>
          <button
            type="button"
            disabled={dni.length !== 8 || !nombre.trim()}
            onClick={() => onRegistrarPod(dni, nombre)}
            className="btn-bw"
          >
            Sellar Prueba de Entrega (RE_PodTriada)
          </button>
        </div>
      ) : (
        <div className="stack-sm">
          <div>
            <label className="field-label">Motivo de Incidencia</label>
            <select
              value={motivo}
              onChange={(e) => setMotivo(e.target.value)}
              className="select-bw"
            >
              <option value="CLIENTE_AUSENTE">Cliente ausente en domicilio</option>
              <option value="DIRECCION_ERRONEA">Dirección no encontrada</option>
              <option value="PAQUETE_DANADO">Rechazo por empaque dañado</option>
            </select>
          </div>
          <button
            type="button"
            onClick={() => onRegistrarIncidencia(motivo)}
            className="btn-bw"
          >
            Registrar Incidencia (RE_IncRepMax)
          </button>
        </div>
      )}
    </div>
  );
};
