from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestBarcodeVariantCode(TransactionCase):

    def test_barcode_find(self):
        template = self.env["product.template"].create({
            "name": "AE Women Baggy Denim",
            "barcode": "TO-BC-001",
            "default_code": "TO-BC-001",
            "is_storable": True,
        })
        Code = self.env["trendy.overruns.variant.code"]
        Code.create({"code": "TO-BC-001-14", "product_tmpl_id": template.id})
        self.assertEqual(Code.barcode_find(" to-bc-001-14 "), "TO-BC-001")
        self.assertFalse(Code.barcode_find("TO-BC-001-99"))

        template.product_variant_id.barcode = False
        self.assertEqual(Code.barcode_find("TO-BC-001-14"), "TO-BC-001", "Falls back to the internal reference")

        template.active = False
        self.assertFalse(Code.barcode_find("TO-BC-001-14"))
