from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestBranchProductAccess(TransactionCase):

    def setUp(self):
        super().setUp()
        self.branch = self.env["res.users"].create({
            "name": "Branch Barcode Tester", "login": "branch.barcode.tester@example.com",
            "group_ids": [(6, 0, [self.env.ref("point_of_sale.group_pos_user").id,
                                  self.env.ref("trendy_overruns_barcode.group_branch_product_barcode").id])],
        })
        self.template = self.env["product.template"].create({"name": "Branch Tee", "list_price": 299, "available_in_pos": True})

    def test_barcode_and_delete_only(self):
        tmpl = self.template.with_user(self.branch)
        tmpl.barcode = "BR-0001"
        self.assertEqual(self.template.barcode, "BR-0001")
        tmpl.product_variant_id.barcode = "BR-0002"
        self.assertEqual(self.template.product_variant_id.barcode, "BR-0002")
        with self.assertRaises(AccessError):
            tmpl.list_price = 1
        with self.assertRaises(AccessError):
            self.env["product.template"].with_user(self.branch).create({"name": "Not allowed"})
        tmpl.active = False
        self.assertFalse(self.template.active, "Branch accounts can archive")
        tmpl.active = True
        tmpl.unlink()
        self.assertFalse(self.template.exists())
