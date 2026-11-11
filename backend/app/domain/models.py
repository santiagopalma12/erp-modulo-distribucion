from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import List, Optional


class EstadoDespacho(str, Enum):
    PROGRAMADO = "PROGRAMADO"
    EN_CARGA = "EN_CARGA"
    EN_RUTA = "EN_RUTA"
    ENTREGA_PARCIAL = "ENTREGA_PARCIAL"
    ENTREGADO = "ENTREGADO"
    INCIDENCIA = "INCIDENCIA"
    DEVUELTO = "DEVUELTO"


class TipoEventoOutbox(str, Enum):
    DESPACHO_INICIADO = "DESPACHO_INICIADO"
    ENTREGA_CONFORME = "ENTREGA_CONFORME"
    INCIDENCIA_REINTENTO = "INCIDENCIA_REINTENTO"
    DESPACHO_FALLIDO = "DESPACHO_FALLIDO"


@dataclass
class Vehiculo:
    veh_id: int
    placa: str
    modelo: str
    cap_kg: Decimal
    cap_m3: Decimal
    odometro_km: Decimal = Decimal("0.00")
    estado: str = "DISPONIBLE"


@dataclass
class Conductor:
    con_id: int
    dni: str
    nombres: str
    brevete: str
    venc_licencia: date
    estado: str = "DISPONIBLE"


@dataclass
class Bulto:
    codigo_qr: str
    ped_item_id: str
    descripcion: str
    cantidad: int
    peso_kg: Decimal
    volumen_m3: Decimal


@dataclass
class GuiaRemision:
    serie: str
    correlativo: str
    comprobante_ref: str
    cdr_codigo: str
    cdr_mensaje: str
    hash_qr: str
    estado_sunat: str = "ACEPTADO"


@dataclass
class EntregaPod:
    receptor_dni: str
    receptor_nombre: str
    firma_hash: str
    foto_url: str
    latitud: Decimal
    longitud: Decimal
    inmutable: bool = True
    fecha_entrega: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class EventoOutbox:
    evt_id: int
    des_id: int
    tipo: TipoEventoOutbox
    modulo_destino: str
    payload: dict
    estado: str = "PENDIENTE"
    reintentos: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class Despacho:
    des_id: int
    des_codigo: str
    ped_sol_cod: str
    idempotency_key: str
    veh_id: int
    con_id: int
    ubigeo_destino: str
    dir_destino: str
    bultos: List[Bulto] = field(default_factory=list)
    peso_total_kg: Decimal = Decimal("0.00")
    vol_total_m3: Decimal = Decimal("0.000")
    costo_flete: Decimal = Decimal("0.00")
    intentos_visita: int = 0
    estado: EstadoDespacho = EstadoDespacho.PROGRAMADO
    guia_remision: Optional[GuiaRemision] = None
    pod: Optional[EntregaPod] = None
