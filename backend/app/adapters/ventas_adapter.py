import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol


class IVentasService(Protocol):
    """Puerto de salida hacia Ventas Virtuales (Equipo 1 · Tribu 2)."""

    def obtener_pedido(self, ped_sol_cod: str) -> Optional[Dict[str, Any]]:
        ...

    def listar_pedidos_aprobados(self) -> List[Dict[str, Any]]:
        ...


class VentasMockAdapter:
    """Adaptador simulado que lee fixtures JSON determinísticos cuando Ventas no está disponible."""

    def __init__(self, mock_file: Optional[Path] = None) -> None:
        default_path = Path(__file__).resolve().parents[2] / "mocks" / "mock_ventas_pedidos.json"
        self.mock_file = mock_file or default_path

    def _cargar_datos(self) -> List[Dict[str, Any]]:
        with self.mock_file.open("r", encoding="utf-8") as f:
            return json.load(f)

    def obtener_pedido(self, ped_sol_cod: str) -> Optional[Dict[str, Any]]:
        for pedido in self._cargar_datos():
            if pedido.get("ped_sol_cod") == ped_sol_cod:
                return pedido
        return None

    def listar_pedidos_aprobados(self) -> List[Dict[str, Any]]:
        return [p for p in self._cargar_datos() if p.get("estado") == "PAGADO"]


class VentasHttpAdapter:
    """Adaptador HTTP real hacia el microservicio de Ventas Virtuales."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def obtener_pedido(self, ped_sol_cod: str) -> Optional[Dict[str, Any]]:
        import httpx

        resp = httpx.get(f"{self.base_url}/api/v1/pedidos/{ped_sol_cod}", timeout=5.0)
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()

    def listar_pedidos_aprobados(self) -> List[Dict[str, Any]]:
        import httpx

        resp = httpx.get(f"{self.base_url}/api/v1/pedidos?estado=PAGADO", timeout=5.0)
        resp.raise_for_status()
        return resp.json()
