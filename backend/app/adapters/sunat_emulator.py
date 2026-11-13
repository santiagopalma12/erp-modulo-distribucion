import hashlib
from typing import Tuple

from ..domain.models import GuiaRemision


class SunatGreEmulator:
    """Emulador offline de WebService SUNAT (Estándar UBL 2.1) para Guías de Remisión Electrónicas."""

    def __init__(self, ruc_emisor: str = "20163646499") -> None:
        self.ruc_emisor = ruc_emisor
        self._correlativo = 1

    def emitir_gre(self, des_codigo: str, comprobante_ref: str, ubigeo_destino: str) -> GuiaRemision:
        if not ubigeo_destino or len(ubigeo_destino) != 6 or not ubigeo_destino.isdigit():
            return GuiaRemision(
                serie="T001",
                correlativo=f"{self._correlativo:08d}",
                comprobante_ref=comprobante_ref,
                cdr_codigo="2017",
                cdr_mensaje="Error 2017 SUNAT: UBIGEO de llegada inválido.",
                hash_qr="",
                estado_sunat="RECHAZADO",
            )

        correlativo_str = f"{self._correlativo:08d}"
        self._correlativo += 1
        raw = f"{self.ruc_emisor}|09|T001-{correlativo_str}|{comprobante_ref}|{des_codigo}|{ubigeo_destino}"
        hash_qr = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32]

        return GuiaRemision(
            serie="T001",
            correlativo=correlativo_str,
            comprobante_ref=comprobante_ref,
            cdr_codigo="0",
            cdr_mensaje=f"La Guia de Remision T001-{correlativo_str} ha sido aceptada (Modo Simulado UBL 2.1).",
            hash_qr=hash_qr,
            estado_sunat="ACEPTADO",
        )
