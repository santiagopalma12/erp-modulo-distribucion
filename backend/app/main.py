from decimal import Decimal
from typing import List

from .domain.models import Bulto, EntregaPod
from .domain.rules import ReglaNegocioError
from .services.despacho_service import DespachoService

service = DespachoService()

try:
    from fastapi import FastAPI, Header, HTTPException
    from pydantic import BaseModel

    app = FastAPI(
        title="ERP UNSA - Módulo de Distribución y Despacho",
        version="1.0.0",
        description="API REST desacoplada (Tribu 2 · Equipo 4)",
    )

    class BultoIn(BaseModel):
        codigo_qr: str
        ped_item_id: str
        descripcion: str
        cantidad: int
        peso_kg: float
        volumen_m3: float

    class DespachoIn(BaseModel):
        ped_sol_cod: str
        veh_id: int
        con_id: int
        ubigeo_destino: str
        dir_destino: str
        comprobante_ref: str
        bultos: List[BultoIn]

    class PodIn(BaseModel):
        receptor_dni: str
        receptor_nombre: str
        firma_hash: str
        foto_url: str
        latitud: float
        longitud: float
        lat_destino: float
        lon_destino: float

    @app.get("/health")
    def health():
        return {"status": "ok", "modulo": "distribucion"}

    @app.post("/api/v1/despachos", status_code=201)
    def crear_despacho(payload: DespachoIn, idempotency_key: str = Header(..., alias="Idempotency-Key")):
        try:
            bultos = [
                Bulto(
                    codigo_qr=b.codigo_qr,
                    ped_item_id=b.ped_item_id,
                    descripcion=b.descripcion,
                    cantidad=b.cantidad,
                    peso_kg=Decimal(str(b.peso_kg)),
                    volumen_m3=Decimal(str(b.volumen_m3)),
                )
                for b in payload.bultos
            ]
            des = service.crear_despacho(
                ped_sol_cod=payload.ped_sol_cod,
                idempotency_key=idempotency_key,
                veh_id=payload.veh_id,
                con_id=payload.con_id,
                bultos=bultos,
                ubigeo_destino=payload.ubigeo_destino,
                dir_destino=payload.dir_destino,
                comprobante_ref=payload.comprobante_ref,
            )
            return {"des_id": des.des_id, "des_codigo": des.des_codigo, "estado": des.estado.value}
        except ReglaNegocioError as exc:
            raise HTTPException(status_code=422, detail={"codigo": exc.codigo_regla, "mensaje": exc.mensaje})

    @app.get("/api/v1/despachos/{des_id}/estado")
    def consultar_estado(des_id: int):
        des = service.despachos.get(des_id)
        if not des:
            raise HTTPException(status_code=404, detail="Despacho no encontrado")
        return {
            "des_id": des.des_id,
            "des_codigo": des.des_codigo,
            "ped_sol_cod": des.ped_sol_cod,
            "estado": des.estado.value,
            "peso_total_kg": float(des.peso_total_kg),
        }

    @app.post("/api/v1/despachos/{des_id}/entrega-pod")
    def registrar_pod(des_id: int, payload: PodIn):
        if des_id not in service.despachos:
            raise HTTPException(status_code=404, detail="Despacho no encontrado")
        try:
            pod = EntregaPod(
                receptor_dni=payload.receptor_dni,
                receptor_nombre=payload.receptor_nombre,
                firma_hash=payload.firma_hash,
                foto_url=payload.foto_url,
                latitud=Decimal(str(payload.latitud)),
                longitud=Decimal(str(payload.longitud)),
            )
            des = service.registrar_entrega_pod(
                des_id=des_id,
                pod=pod,
                lat_destino=Decimal(str(payload.lat_destino)),
                lon_destino=Decimal(str(payload.lon_destino)),
            )
            return {"des_id": des.des_id, "estado": des.estado.value, "pod_inmutable": True}
        except ReglaNegocioError as exc:
            raise HTTPException(status_code=422, detail={"codigo": exc.codigo_regla, "mensaje": exc.mensaje})

except ImportError:
    app = None
