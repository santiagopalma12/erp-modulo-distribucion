from decimal import Decimal
from pathlib import Path
import sys
import unittest

# Asegurar que backend/ sea importable en unittest y pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.adapters.ventas_adapter import VentasMockAdapter
from app.domain.models import Bulto, EntregaPod, EstadoDespacho, TipoEventoOutbox
from app.domain.rules import ReglaNegocioError
from app.services.despacho_service import DespachoService


class TestDistribucionModulo(unittest.TestCase):
    def setUp(self) -> None:
        self.service = DespachoService()

    def _bulto_estandar(self, peso: str = "425.00", vol: str = "1.250") -> Bulto:
        return Bulto(
            codigo_qr="QR-BULTO-0001-A",
            ped_item_id="ITEM-101",
            descripcion="Cemento Portland Tipo I",
            cantidad=10,
            peso_kg=Decimal(peso),
            volumen_m3=Decimal(vol),
        )

    def test_flujo_completo_outbox_gre_pod_y_odometro(self) -> None:
        odometro_inicial = self.service.vehiculos[1].odometro_km
        des = self.service.crear_despacho(
            ped_sol_cod="PED-2026-0001",
            idempotency_key="KEY-0001",
            veh_id=1,
            con_id=1,
            bultos=[self._bulto_estandar()],
            ubigeo_destino="040103",
            dir_destino="Av. Ejército 712, Cayma",
            comprobante_ref="F001-00004521",
        )
        self.assertEqual(des.estado, EstadoDespacho.PROGRAMADO)
        self.assertEqual(des.guia_remision.estado_sunat, "ACEPTADO")

        # Iniciar ruta emite DESPACHO_INICIADO
        des = self.service.iniciar_ruta(des.des_id)
        self.assertEqual(des.estado, EstadoDespacho.EN_RUTA)
        self.assertEqual(self.service.outbox_eventos[-1].tipo, TipoEventoOutbox.DESPACHO_INICIADO)

        # Registrar entrega POD dentro de geocerca actualiza odómetro y emite ENTREGA_CONFORME
        pod = EntregaPod(
            receptor_dni="72458910",
            receptor_nombre="María Fernanda Quispe",
            firma_hash="sha256-firma-val",
            foto_url="https://cdn.unsa.edu.pe/pod/0001.jpg",
            latitud=Decimal("-16.389120"),
            longitud=Decimal("-71.548210"),
        )
        des = self.service.registrar_entrega_pod(
            des_id=des.des_id,
            pod=pod,
            lat_destino=Decimal("-16.389150"),
            lon_destino=Decimal("-71.548200"),
            km_recorridos=Decimal("14.50"),
        )
        self.assertEqual(des.estado, EstadoDespacho.ENTREGADO)
        self.assertEqual(self.service.vehiculos[1].odometro_km, odometro_inicial + Decimal("14.50"))
        self.assertEqual(self.service.outbox_eventos[-1].tipo, TipoEventoOutbox.ENTREGA_CONFORME)

        # RE_PodInm: No se permite sobrescribir una entrega cerrada
        with self.assertRaises(ReglaNegocioError) as ctx:
            self.service.registrar_entrega_pod(
                des_id=des.des_id,
                pod=pod,
                lat_destino=Decimal("-16.389150"),
                lon_destino=Decimal("-71.548200"),
            )
        self.assertEqual(ctx.exception.codigo_regla, "RE_PodInm")

    def test_regla_sobrecarga_vehiculo_RE_VehCapSob(self) -> None:
        # Vehículo 1 soporta máximo 800 kg; enviamos 1500 kg
        with self.assertRaises(ReglaNegocioError) as ctx:
            self.service.crear_despacho(
                ped_sol_cod="PED-2026-0002",
                idempotency_key="KEY-OVERLOAD",
                veh_id=1,
                con_id=1,
                bultos=[self._bulto_estandar(peso="1500.00", vol="2.400")],
                ubigeo_destino="040101",
                dir_destino="Calle Santa Catalina 214",
                comprobante_ref="F001-00004522",
            )
        self.assertEqual(ctx.exception.codigo_regla, "RE_VehCapSob")

    def test_idempotencia_evita_duplicados(self) -> None:
        d1 = self.service.crear_despacho(
            ped_sol_cod="PED-2026-0001",
            idempotency_key="KEY-IDEM-99",
            veh_id=1,
            con_id=1,
            bultos=[self._bulto_estandar()],
            ubigeo_destino="040103",
            dir_destino="Av. Ejército 712",
            comprobante_ref="F001-00004521",
        )
        d2 = self.service.crear_despacho(
            ped_sol_cod="PED-2026-0001",
            idempotency_key="KEY-IDEM-99",
            veh_id=1,
            con_id=1,
            bultos=[self._bulto_estandar()],
            ubigeo_destino="040103",
            dir_destino="Av. Ejército 712",
            comprobante_ref="F001-00004521",
        )
        self.assertEqual(d1.des_id, d2.des_id)
        self.assertEqual(len(self.service.despachos), 1)

    def test_incidencias_max_reintentos_RE_IncRepMax(self) -> None:
        des = self.service.crear_despacho(
            ped_sol_cod="PED-2026-0001",
            idempotency_key="KEY-INC-1",
            veh_id=1,
            con_id=1,
            bultos=[self._bulto_estandar()],
            ubigeo_destino="040103",
            dir_destino="Av. Ejército 712",
            comprobante_ref="F001-00004521",
        )
        self.service.registrar_incidencia(des.des_id, "CLIENTE_AUSENTE")
        self.service.registrar_incidencia(des.des_id, "CLIENTE_AUSENTE")
        with self.assertRaises(ReglaNegocioError) as ctx:
            self.service.registrar_incidencia(des.des_id, "CLIENTE_AUSENTE")
        self.assertEqual(ctx.exception.codigo_regla, "RE_IncRepMax")
        self.assertEqual(des.estado, EstadoDespacho.DEVUELTO)
        self.assertEqual(self.service.outbox_eventos[-1].tipo, TipoEventoOutbox.DESPACHO_FALLIDO)

    def test_mock_adapter_ventas(self) -> None:
        adapter = VentasMockAdapter()
        aprobados = adapter.listar_pedidos_aprobados()
        self.assertEqual(len(aprobados), 2)
        self.assertEqual(adapter.obtener_pedido("PED-2026-0003")["estado"], "ANULADO")


if __name__ == "__main__":
    unittest.main()
