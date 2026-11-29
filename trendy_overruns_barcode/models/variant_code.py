from odoo import api, models


class VariantCode(models.Model):
    _inherit = "trendy.overruns.variant.code"

    @api.model
    def barcode_find(self, code):
        """Barcode app lookup: the product barcode behind a Disloq variant code, or False.

        Stock is kept per product, so the size/colour part of the code is not needed here.
        """
        record = self.search([("code", "=", (code or "").strip().upper())], limit=1)
        product = record.product_tmpl_id.product_variant_id
        if not product.active:
            return False
        return product.barcode or product.default_code or False
