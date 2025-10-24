import xmlrpc.client
import os
import logging
from typing import TypedDict, Optional, Any


class LocationInfo(TypedDict):
    name: str
    quantity: int


class ProductInfo(TypedDict):
    name: str
    sku: str
    quantity: int
    locations: list[LocationInfo]


class OdooClient:
    """A client to interact with the Odoo XML-RPC API."""

    def __init__(self):
        self.url = os.getenv("ODOO_URL", "")
        self.db = os.getenv("ODOO_DB", "")
        self.username = os.getenv("ODOO_USERNAME", "")
        self.password = os.getenv("ODOO_PASSWORD", "")
        self.uid: Optional[int] = None
        self.models: Optional[xmlrpc.client.ServerProxy] = None
        if not all([self.url, self.db, self.username, self.password]):
            raise ValueError("Odoo environment variables are not fully configured.")
        if not self.url.startswith("http://") and (not self.url.startswith("https://")):
            self.url = f"https://{self.url}"

    def _connect(self) -> None:
        """Establishes connection and authenticates with the Odoo server."""
        try:
            common = xmlrpc.client.ServerProxy(f"{self.url}/xmlrpc/2/common")
            self.uid = common.authenticate(self.db, self.username, self.password, {})
            if not self.uid:
                raise ConnectionRefusedError(
                    "Authentication failed. Check credentials."
                )
            self.models = xmlrpc.client.ServerProxy(f"{self.url}/xmlrpc/2/object")
            logging.info(f"Successfully connected to Odoo as user ID {self.uid}")
        except (xmlrpc.client.ProtocolError, ConnectionRefusedError, OSError) as e:
            logging.exception(f"Odoo connection failed: {e}")
            raise ConnectionError(
                f"Could not connect to Odoo server at {self.url}. Please check the URL and server status."
            ) from e

    def _get_models(self) -> xmlrpc.client.ServerProxy:
        """Returns an authenticated models proxy, connecting if necessary."""
        if not self.models or not self.uid:
            self._connect()
        if not self.models:
            raise ConnectionError("Failed to initialize Odoo models proxy.")
        return self.models

    def _execute_kw(
        self, model: str, method: str, args: list, kwargs: Optional[dict] = None
    ) -> list | int | bool:
        """Executes a method on the Odoo server with error handling."""
        if kwargs is None:
            kwargs = {}
        try:
            models = self._get_models()
            return models.execute_kw(
                self.db, self.uid, self.password, model, method, args, kwargs
            )
        except Exception as e:
            logging.exception(f"Odoo API error on {model}.{method}: {e}")
            try:
                self._connect()
                models = self._get_models()
                return models.execute_kw(
                    self.db, self.uid, self.password, model, method, args, kwargs
                )
            except Exception as retry_e:
                logging.exception(f"Odoo API error on retry: {retry_e}")
                raise RuntimeError(
                    "An error occurred while communicating with the Odoo database."
                ) from retry_e

    def search_product_by_barcode(self, barcode: str) -> Optional[ProductInfo]:
        """Searches for a product by its barcode and returns its stock info."""
        domain = [("barcode", "=", barcode)]
        fields = ["name", "default_code", "qty_available"]
        product_data = self._execute_kw(
            "product.product", "search_read", [domain], {"fields": fields, "limit": 1}
        )
        if not product_data:
            return None
        product = product_data[0]
        product_id = product["id"]
        quant_domain = [("product_id", "=", product_id), ("quantity", ">", 0)]
        quant_fields = ["location_id", "quantity"]
        stock_quants = self._execute_kw(
            "stock.quant", "search_read", [quant_domain], {"fields": quant_fields}
        )
        locations: list[LocationInfo] = []
        if isinstance(stock_quants, list):
            for quant in stock_quants:
                if quant.get("location_id"):
                    _, display_name = quant["location_id"]
                    location_name = display_name.split("/")[-1].strip()
                    locations.append(
                        {
                            "name": location_name,
                            "quantity": int(quant.get("quantity", 0)),
                        }
                    )
        if not locations:
            locations.append({"name": "N/A", "quantity": 0})
        return {
            "name": product.get("name", "N/A"),
            "sku": product.get("default_code", "N/A"),
            "quantity": int(product.get("qty_available", 0)),
            "locations": locations,
        }