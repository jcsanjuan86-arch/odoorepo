from odoo import fields, models
from odoo.fields import Domain

RETURN_POLICY = ("RETURN POLICY: Items may be exchanged within 7 days with this receipt "
                 "and tags attached. No cash refund. Present the barcode below at any branch.")


class PosConfig(models.Model):
    _inherit = "pos.config"

    to_store_name = fields.Char("Receipt Store Name", help="Printed at the top of every receipt.")
    to_store_address = fields.Text("Receipt Store Address", help="Complete branch address printed under the store name.")
    to_return_policy = fields.Text("Receipt Return Policy", default=RETURN_POLICY,
                                   help="Printed above the receipt barcode. Leave empty to hide both.")
    to_peso_discounts = fields.Char("Quick Peso Discounts", default="20,30,50",
                                    help="Peso amounts offered as one-tap discount buttons, separated by commas.")


class PosConfigReceiptLookup(models.Model):
    _inherit = "pos.config"

    def _get_paid_orders_config_domain(self):
        # A receipt-number lookup (scanned barcode) may find a sale from any branch of the same company,
        # so items can be exchanged anywhere; the normal paid-orders list stays per branch.
        if self.env.context.get("to_receipt_lookup"):
            return Domain("config_id", "in", self._to_lookup_configs().ids)
        return super()._get_paid_orders_config_domain()

    def _to_lookup_configs(self):
        self.ensure_one()
        return self | self.trusted_config_ids | self.search([("company_id", "=", self.company_id.id)])
