from odoo import api, models


class PosOrder(models.Model):
    _inherit = "pos.order"

    @api.model
    def search_paid_order_ids(self, config_id, domain, limit, offset):
        if any(isinstance(leaf, (list, tuple)) and leaf and leaf[0] == "pos_reference" for leaf in domain or []):
            self = self.with_context(to_receipt_lookup=True)
        return super(PosOrder, self).search_paid_order_ids(config_id, domain, limit, offset)
