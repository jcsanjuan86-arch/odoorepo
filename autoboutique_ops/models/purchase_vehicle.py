from odoo import api, fields, models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    ab_vehicle_id = fields.Many2one(
        "autoboutique.vehicle", string="Vehicle", index=True, copy=False,
        domain="[('company_id', '=', company_id)]",
        help="The car this order is for. Its plate number, year and model print on the PO.")
    ab_uses_vehicles = fields.Boolean(compute="_compute_ab_uses_vehicles")

    @api.depends("company_id")
    def _compute_ab_uses_vehicles(self):
        # Only companies that keep cars (Autoboutique) show the Vehicle field.
        Vehicle = self.env["autoboutique.vehicle"].sudo()
        for order in self:
            order.ab_uses_vehicles = bool(Vehicle.search_count([("company_id", "=", order.company_id.id)], limit=1))


class Vehicle(models.Model):
    _inherit = "autoboutique.vehicle"

    def _ab_unit_label(self):
        """'2024 Mitsubishi Mirage GLS' for printed documents."""
        self.ensure_one()
        return " ".join(str(p) for p in (self.model_year, self.make, self.model, self.variant) if p)
