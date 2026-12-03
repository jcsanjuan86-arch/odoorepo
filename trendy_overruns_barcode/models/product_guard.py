from odoo import _, models
from odoo.exceptions import AccessError

# What the branch accounts may change on a product: its barcodes, and archive it
# (Odoo refuses to delete a POS product while a register is open).
BRANCH_FIELDS = {"barcode", "disloq_code_ids", "active"}


def _check_branch_write(records, vals):
    env = records.env
    if env.su or env.user.has_group("product.group_product_manager"):
        return
    if not env.user.has_group("trendy_overruns_barcode.group_branch_product_barcode"):
        return
    blocked = set(vals) - BRANCH_FIELDS
    if blocked:
        raise AccessError(_("Branch accounts can only add or change barcodes. Ask the office to change: %s",
                            ", ".join(sorted(records._fields[f].string for f in blocked if f in records._fields))))


class ProductTemplate(models.Model):
    _inherit = "product.template"

    def write(self, vals):
        _check_branch_write(self, vals)
        return super().write(vals)


class ProductProduct(models.Model):
    _inherit = "product.product"

    def write(self, vals):
        _check_branch_write(self, vals)
        return super().write(vals)
