from odoo import SUPERUSER_ID, api

from odoo.addons.trendy_overruns_pos.hooks import _barcode_policy_text, _link_branches, _overruns_configs


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    _company, configs = _overruns_configs(env)
    _link_branches(configs)
    _barcode_policy_text(configs)
