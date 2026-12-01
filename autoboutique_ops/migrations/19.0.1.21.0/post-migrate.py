from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Link the parts POs that material requests already created to their car."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    for mrf in env["autoboutique.mrf"].search([("purchase_order_id", "!=", False)]):
        if not mrf.purchase_order_id.ab_vehicle_id:
            mrf.purchase_order_id.ab_vehicle_id = mrf.vehicle_id
