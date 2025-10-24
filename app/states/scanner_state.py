import reflex as rx
import asyncio
import logging
from typing import TypedDict, Optional
from app.utils.odoo_client import OdooClient, ProductInfo


class ScannerState(rx.State):
    """Manages the state for the barcode scanner application."""

    barcode: str = ""
    scanned_product: Optional[ProductInfo] = None
    is_loading: bool = False
    error_message: str = ""
    is_valid_barcode: bool = True

    @rx.event
    def set_barcode(self, value: str):
        """Updates the barcode value and validates it."""
        self.barcode = value
        self._validate_barcode()

    def _validate_barcode(self):
        """Simple validation to check if barcode is not empty."""
        if self.barcode.strip():
            self.is_valid_barcode = True
            self.error_message = ""
        else:
            self.is_valid_barcode = False
            self.error_message = "Barcode cannot be empty."

    @rx.event(background=True)
    async def search_product(self):
        """Searches for a product in Odoo based on the barcode."""
        async with self:
            if not self.barcode.strip():
                self.is_valid_barcode = False
                self.error_message = "Please enter a barcode."
                return
            self.is_loading = True
            self.scanned_product = None
            self.error_message = ""
        try:
            await asyncio.sleep(0.5)
            client = OdooClient()
            product = await asyncio.to_thread(
                client.search_product_by_barcode, self.barcode.strip()
            )
            async with self:
                if product:
                    self.scanned_product = product
                else:
                    self.error_message = (
                        f'Product with barcode "{self.barcode}" not found in Odoo.'
                    )
        except Exception as e:
            logging.exception(f"Error searching for product: {e}")
            async with self:
                self.error_message = str(e)
        finally:
            async with self:
                self.is_loading = False