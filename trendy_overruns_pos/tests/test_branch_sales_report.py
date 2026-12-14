import base64
import io
from datetime import date

from odoo.tests.common import TransactionCase, tagged

from ..models.branch_sales_report import branch_label, method_bucket


@tagged("post_install", "-at_install")
class TestBranchSalesReport(TransactionCase):

    def test_labels_and_buckets(self):
        config = self.env["pos.config"].new({"name": "Overruns Tomas Morato POS"})
        self.assertEqual(branch_label(config), "Tomas Morato")
        Method = self.env["pos.payment.method"]
        self.assertEqual(method_bucket(Method.new({"name": "Cash", "is_cash_count": True})), "Cash")
        self.assertEqual(method_bucket(Method.new({"name": "Credit Card"})), "Credit card")
        self.assertEqual(method_bucket(Method.new({"name": "Debit Card"})), "Debit card")
        self.assertEqual(method_bucket(Method.new({"name": "Ewallet"})), "E-wallet")
        self.assertEqual(method_bucket(Method.new({"name": "Customer Account"})), "Others")

    def test_weeks_are_monday_to_sunday(self):
        report = self.env["trendy.branch.sales.report"].create({
            "date_from": date(2026, 11, 1), "date_to": date(2026, 11, 30)})
        weeks = report._weeks()
        self.assertEqual(weeks[0], (date(2026, 11, 1), date(2026, 11, 1)))
        self.assertEqual(weeks[1], (date(2026, 11, 2), date(2026, 11, 8)))
        self.assertEqual(weeks[-1], (date(2026, 11, 30), date(2026, 11, 30)))

    def test_export_downloads_xlsx(self):
        report = self.env["trendy.branch.sales.report"].create({
            "date_from": date(2026, 11, 1), "date_to": date(2026, 11, 7)})
        action = report.action_export()
        self.assertEqual(action["type"], "ir.actions.act_url")
        attachment = self.env["ir.attachment"].search(
            [("res_model", "=", report._name), ("res_id", "=", report.id)])
        content = base64.b64decode(attachment.datas)
        self.assertTrue(content.startswith(b"PK"), "xlsx is a zip file")
        self.assertTrue(io.BytesIO(content).getbuffer().nbytes > 1000)
