import React from "react";
import { IndicadoresTribu } from "../types/distribucion";

interface Props {
  indicadores: IndicadoresTribu;
}

export const IndicadoresPanel: React.FC<Props> = ({ indicadores }) => {
  const cards = [
    { label: "Pedidos Emitidos", value: indicadores.emitidos, color: "border-slate-300" },
    { label: "Pagados", value: indicadores.pagados, color: "border-blue-400" },
    { label: "En Despacho", value: indicadores.enDespacho, color: "border-amber-400" },
    { label: "Completados (POD)", value: indicadores.completados, color: "border-emerald-500" },
    { label: "Incidencias", value: indicadores.incidencias, color: "border-orange-500" },
    { label: "Fallidos / Cuarentena", value: indicadores.fallidos, color: "border-red-500" },
  ];

  return (
    <section className="grid grid-cols-2 md:grid-cols-6 gap-3 mb-6">
      {cards.map((c) => (
        <div key={c.label} className={`bg-white rounded-lg p-3 shadow-sm border-l-4 ${c.color}`}>
          <p className="text-xs text-slate-500 font-medium">{c.label}</p>
          <p className="text-2xl font-bold text-slate-800 mt-1">{c.value}</p>
        </div>
      ))}
    </section>
  );
};
