from datetime import date
from decimal import Decimal
import math
from typing import Iterable, Optional

from .models import Bulto, Conductor, EntregaPod, GuiaRemision, Vehiculo


class ReglaNegocioError(ValueError):
    """Error lanzado cuando se viola una regla dura del dominio de Distribución."""

    def __init__(self, codigo_regla: str, mensaje: str) -> None:
        self.codigo_regla = codigo_regla
        self.mensaje = mensaje
        super().__init__(f"[{codigo_regla}] {mensaje}")


def validar_capacidad_vehiculo(vehiculo: Vehiculo, bultos: Iterable[Bulto]) -> tuple[Decimal, Decimal]:
    """RE_VehCapSob: Impide asignar carga que exceda peso (kg) o cubicaje (m3) del vehículo."""
    peso_total = sum((b.peso_kg for b in bultos), Decimal("0.00"))
    vol_total = sum((b.volumen_m3 for b in bultos), Decimal("0.000"))

    if peso_total > vehiculo.cap_kg:
        exceso = peso_total - vehiculo.cap_kg
        raise ReglaNegocioError(
            "RE_VehCapSob",
            f"Capacidad excedida por {exceso} kg en vehículo {vehiculo.placa} (máx {vehiculo.cap_kg} kg).",
        )
    if vol_total > vehiculo.cap_m3:
        exceso_m3 = vol_total - vehiculo.cap_m3
        raise ReglaNegocioError(
            "RE_VehCapSob",
            f"Volumen excedido por {exceso_m3} m3 en vehículo {vehiculo.placa} (máx {vehiculo.cap_m3} m3).",
        )
    return peso_total, vol_total


def validar_conductor_habilitado(conductor: Conductor, fecha_actual: Optional[date] = None) -> None:
    """Valida que el conductor tenga brevete vigente y estado DISPONIBLE."""
    hoy = fecha_actual or date.today()
    if conductor.venc_licencia < hoy:
        raise ReglaNegocioError(
            "RE_ConLicVen",
            f"Licencia {conductor.brevete} de {conductor.nombres} vencida el {conductor.venc_licencia}.",
        )
    if conductor.estado != "DISPONIBLE":
        raise ReglaNegocioError(
            "RE_ConNoDisp",
            f"Conductor {conductor.nombres} no disponible (estado actual: {conductor.estado}).",
        )


def validar_salida_con_gre(guia: Optional[GuiaRemision], ubigeo_destino: str) -> None:
    """RE_RutSalGre: Ninguna unidad sale a ruta sin GRE validada (CDR ACEPTADO) y UBIGEO de 6 dígitos."""
    if not ubigeo_destino or len(ubigeo_destino.strip()) != 6 or not ubigeo_destino.isdigit():
        raise ReglaNegocioError(
            "RE_RutSalGre",
            f"UBIGEO destino inválido '{ubigeo_destino}'. SUNAT exige exactamente 6 dígitos.",
        )
    if guia is None or guia.estado_sunat != "ACEPTADO" or guia.cdr_codigo != "0":
        raise ReglaNegocioError(
            "RE_RutSalGre",
            "No se permite iniciar ruta sin Guía de Remisión Electrónica (GRE) aceptada por SUNAT.",
        )


def validar_pod_y_geocerca(
    pod: EntregaPod,
    lat_destino: Decimal,
    lon_destino: Decimal,
    radio_max_metros: float = 150.0,
) -> float:
    """RE_PodTriada y RE_PodGeoCer: Exige DNI + firma + foto y cercanía GPS <= 150 m."""
    if not pod.receptor_dni or len(pod.receptor_dni) != 8 or not pod.firma_hash or not pod.foto_url:
        raise ReglaNegocioError(
            "RE_PodTriada",
            "Prueba de entrega incompleta: se requiere DNI de 8 dígitos, firma digital y fotografía.",
        )

    r_tierra = 6371000.0
    lat1, lon1 = math.radians(float(pod.latitud)), math.radians(float(pod.longitud))
    lat2, lon2 = math.radians(float(lat_destino)), math.radians(float(lon_destino))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    distancia_m = 2 * r_tierra * math.asin(math.sqrt(a))

    if distancia_m > radio_max_metros:
        raise ReglaNegocioError(
            "RE_PodGeoCer",
            f"Entrega fuera de geocerca ({distancia_m:.1f} m > {radio_max_metros:.0f} m permitidos).",
        )
    return distancia_m


def validar_reintento_incidencia(intentos_actuales: int) -> int:
    """RE_IncRepMax: Permite como máximo 2 intentos de visita antes de marcar DESPACHO_FALLIDO."""
    nuevo_intento = intentos_actuales + 1
    if nuevo_intento > 2:
        raise ReglaNegocioError(
            "RE_IncRepMax",
            "Se alcanzó el límite máximo de 2 intentos de visita; corresponde devolución a almacén.",
        )
    return nuevo_intento
