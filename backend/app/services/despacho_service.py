from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Dict, List, Optional

from ..adapters.sunat_emulator import SunatGreEmulator
from ..adapters.ventas_adapter import IVentasService, VentasMockAdapter
from ..domain.models import (
    Bulto,
    Conductor,
    Despacho,
    EntregaPod,
    EstadoDespacho,
    EventoOutbox,
    TipoEventoOutbox,
    Vehiculo,
)
from ..domain.rules import (
    ReglaNegocioError,
    validar_capacidad_vehiculo,
    validar_conductor_habilitado,
    validar_pod_y_geocerca,
    validar_reintento_incidencia,
    validar_salida_con_gre,
)


class DespachoService:
    """Orquestador de casos de uso del Módulo de Distribución con Outbox e idempotencia."""

    def __init__(
        self,
        ventas_adapter: Optional[IVentasService] = None,
        sunat_emulator: Optional[SunatGreEmulator] = None,
    ) -> None:
        self.ventas_adapter = ventas_adapter or VentasMockAdapter()
        self.sunat_emulator = sunat_emulator or SunatGreEmulator()

        # Repositorios en memoria para ejecución y pruebas autónomas
        self.vehiculos: Dict[int, Vehiculo] = {
            1: Vehiculo(1, "V1A-842", "Hyundai H100", Decimal("800.00"), Decimal("5.500"), Decimal("45210.50")),
            2: Vehiculo(2, "V2B-915", "Isuzu NPR", Decimal("3500.00"), Decimal("18.000"), Decimal("81340.00")),
        }
        self.conductores: Dict[int, Conductor] = {
            1: Conductor(1, "45891234", "Carlos Alberto Mendoza Quispe", "Q45891234", date(2028, 6, 30)),
            2: Conductor(2, "47123980", "Luis Miguel Mamani Condori", "Q47123980", date(2027, 11, 15)),
        }
        self.despachos: Dict[int, Despacho] = {}
        self.idempotency_index: Dict[str, int] = {}
        self.outbox_eventos: List[EventoOutbox] = []
        self._seq_des = 1
        self._seq_evt = 1

    def _emitir_outbox(self, des_id: int, tipo: TipoEventoOutbox, modulo_destino: str, payload: dict) -> EventoOutbox:
        evt = EventoOutbox(
            evt_id=self._seq_evt,
            des_id=des_id,
            tipo=tipo,
            modulo_destino=modulo_destino,
            payload=payload,
        )
        self._seq_evt += 1
        self.outbox_eventos.append(evt)
        return evt

    def crear_despacho(
        self,
        ped_sol_cod: str,
        idempotency_key: str,
        veh_id: int,
        con_id: int,
        bultos: List[Bulto],
        ubigeo_destino: str,
        dir_destino: str,
        comprobante_ref: str,
    ) -> Despacho:
        # Idempotencia: evitar despachos duplicados ante reintentos de red
        if idempotency_key in self.idempotency_index:
            return self.despachos[self.idempotency_index[idempotency_key]]

        vehiculo = self.vehiculos.get(veh_id)
        conductor = self.conductores.get(con_id)
        if not vehiculo:
            raise ReglaNegocioError("RE_VehNoEx", f"Vehículo ID {veh_id} no encontrado.")
        if not conductor:
            raise ReglaNegocioError("RE_ConNoEx", f"Conductor ID {con_id} no encontrado.")

        validar_conductor_habilitado(conductor)
        peso_total, vol_total = validar_capacidad_vehiculo(vehiculo, bultos)

        des_id = self._seq_des
        self._seq_des += 1
        des_codigo = f"DES-2026-{des_id:04d}"

        gre = self.sunat_emulator.emitir_gre(des_codigo, comprobante_ref, ubigeo_destino)

        despacho = Despacho(
            des_id=des_id,
            des_codigo=des_codigo,
            ped_sol_cod=ped_sol_cod,
            idempotency_key=idempotency_key,
            veh_id=veh_id,
            con_id=con_id,
            ubigeo_destino=ubigeo_destino,
            dir_destino=dir_destino,
            bultos=bultos,
            peso_total_kg=peso_total,
            vol_total_m3=vol_total,
            costo_flete=Decimal("45.00"),
            estado=EstadoDespacho.PROGRAMADO,
            guia_remision=gre,
        )
        self.despachos[des_id] = despacho
        self.idempotency_index[idempotency_key] = des_id
        return despacho

    def iniciar_ruta(self, des_id: int) -> Despacho:
        despacho = self.despachos[des_id]
        validar_salida_con_gre(despacho.guia_remision, despacho.ubigeo_destino)
        despacho.estado = EstadoDespacho.EN_RUTA
        self.vehiculos[despacho.veh_id].estado = "EN_RUTA"
        self.conductores[despacho.con_id].estado = "EN_RUTA"

        self._emitir_outbox(
            des_id=des_id,
            tipo=TipoEventoOutbox.DESPACHO_INICIADO,
            modulo_destino="VENTAS,ALMACEN",
            payload={
                "des_codigo": despacho.des_codigo,
                "ped_sol_cod": despacho.ped_sol_cod,
                "estado": despacho.estado.value,
                "gre": f"{despacho.guia_remision.serie}-{despacho.guia_remision.correlativo}",
            },
        )
        return despacho

    def registrar_entrega_pod(
        self,
        des_id: int,
        pod: EntregaPod,
        lat_destino: Decimal,
        lon_destino: Decimal,
        km_recorridos: Decimal = Decimal("12.50"),
    ) -> Despacho:
        despacho = self.despachos[des_id]
        if despacho.pod is not None and despacho.pod.inmutable:
            raise ReglaNegocioError("RE_PodInm", "La prueba de entrega (POD) ya fue cerrada y es inmutable.")

        validar_pod_y_geocerca(pod, lat_destino, lon_destino)
        despacho.pod = pod
        despacho.estado = EstadoDespacho.ENTREGADO

        # Equivalente al trigger trg_actualizar_odometro en PostgreSQL
        veh = self.vehiculos[despacho.veh_id]
        veh.odometro_km += km_recorridos
        veh.estado = "DISPONIBLE"
        self.conductores[despacho.con_id].estado = "DISPONIBLE"

        self._emitir_outbox(
            des_id=des_id,
            tipo=TipoEventoOutbox.ENTREGA_CONFORME,
            modulo_destino="FINANZAS,VENTAS",
            payload={
                "des_codigo": despacho.des_codigo,
                "ped_sol_cod": despacho.ped_sol_cod,
                "receptor_dni": pod.receptor_dni,
                "firma_hash": pod.firma_hash,
                "costo_flete": str(despacho.costo_flete),
                "fecha_entrega": datetime.now(timezone.utc).isoformat(),
            },
        )
        return despacho

    def registrar_incidencia(self, des_id: int, motivo: str) -> Despacho:
        despacho = self.despachos[des_id]
        try:
            despacho.intentos_visita = validar_reintento_incidencia(despacho.intentos_visita)
            despacho.estado = EstadoDespacho.INCIDENCIA
            self._emitir_outbox(
                des_id=des_id,
                tipo=TipoEventoOutbox.INCIDENCIA_REINTENTO,
                modulo_destino="VENTAS,ATENCION_CLIENTE",
                payload={"des_codigo": despacho.des_codigo, "intento": despacho.intentos_visita, "motivo": motivo},
            )
        except ReglaNegocioError:
            despacho.estado = EstadoDespacho.DEVUELTO
            self._emitir_outbox(
                des_id=des_id,
                tipo=TipoEventoOutbox.DESPACHO_FALLIDO,
                modulo_destino="ALMACEN,CALIDAD",
                payload={"des_codigo": despacho.des_codigo, "motivo": motivo, "accion": "REINGRESO_CUARENTENA"},
            )
            raise
        return despacho
