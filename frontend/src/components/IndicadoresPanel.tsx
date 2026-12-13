import React from "react";
import { IndicadoresTribu } from "../types/distribucion";

interface Props {
  indicadores: IndicadoresTribu;
}

export const IndicadoresPanel: React.FC<Props> = ({ indicadores }) => {
  const cards = [
    { label: "Emitidos", value: indicadores.emitidos },
    { label: "Pagados", value: indicadores.pagados },
    { label: "En Despacho", value: indicadores.enDespacho },
    { label: "Completados (POD)", value: indicadores.completados },
    { label: "Incidencias", value: indicadores.incidencias },
    { label: "Fallidos", value: indicadores.fallidos },
  ];

  return (
    <section className="kpi-grid">
      {cards.map((c) => (
        <div key={c.label} className="kpi-card">
          <p className="kpi-label">{c.label}</p>
          <p className="kpi-value mono">{c.value}</p>
        </div>
      ))}
    </section>
  );
};
