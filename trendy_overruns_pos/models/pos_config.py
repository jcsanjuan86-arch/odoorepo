from odoo import fields, models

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
