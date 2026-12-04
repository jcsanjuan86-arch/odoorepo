from odoo import SUPERUSER_ID, api

from odoo.addons.trendy_overruns_pos.hooks import _hide_invoice_qr, _overruns_configs


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    company, _configs = _overruns_configs(env)
    _hide_invoice_qr(company)
