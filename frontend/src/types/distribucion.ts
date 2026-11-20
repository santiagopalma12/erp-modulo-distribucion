export type EstadoDespacho =
  | "PROGRAMADO"
  | "EN_CARGA"
  | "EN_RUTA"
  | "ENTREGA_PARCIAL"
  | "ENTREGADO"
  | "INCIDENCIA"
  | "DEVUELTO";

export interface Vehiculo {
  veh_id: number;
  placa: string;
  modelo: string;
  cap_kg: number;
  cap_m3: number;
  estado: "DISPONIBLE" | "EN_RUTA" | "MANTENIMIENTO";
}

export interface PedidoPendiente {
  ped_sol_cod: string;
  cliente_nombre: string;
  dir_destino: string;
  ubigeo_destino: string;
  peso_kg: number;
  volumen_m3: number;
  comprobante_ref: string;
}

export interface IndicadoresTribu {
  emitidos: number;
  pagados: number;
  enDespacho: number;
  completados: number;
  incidencias: number;
  fallidos: number;
}
