from odoo import SUPERUSER_ID, api

from odoo.addons.trendy_overruns_pos.hooks import _overruns_configs, _unlink_branches


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    _company, configs = _overruns_configs(env)
    _unlink_branches(configs)
