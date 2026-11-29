from odoo import http
from odoo.http import request

from odoo.addons.stock_barcode.controllers.stock_barcode import StockBarcodeController


class TrendyStockBarcodeController(StockBarcodeController):

    @http.route()
    def main_menu(self, barcode):
        """Scanning a Disloq variant code on the Barcode main menu opens its product."""
        if barcode and "-" in barcode:
            barcode = request.env["trendy.overruns.variant.code"].barcode_find(barcode) or barcode
        return super().main_menu(barcode)
