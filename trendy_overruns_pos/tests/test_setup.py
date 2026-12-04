from odoo.tests.common import TransactionCase, tagged

from ..hooks import PROGRAM, _hide_invoice_qr, _link_branches, _setup_cashback


@tagged("post_install", "-at_install")
class TestOverrunsPosSetup(TransactionCase):

    def test_cashback_program(self):
        company = self.env.company
        config = self.env["pos.config"].create({"name": "Overruns Lilac Test"})
        _setup_cashback(self.env, company, config)
        program = self.env["loyalty.program"].search([("name", "=", PROGRAM), ("company_id", "=", company.id)])
        self.assertEqual(len(program), 1)
        self.assertEqual(program.program_type, "loyalty")
        self.assertIn(config, program.pos_config_ids)
        self.assertEqual(program.rule_ids.minimum_amount, 1000)
        self.assertEqual(program.rule_ids.reward_point_mode, "money")
        self.assertAlmostEqual(program.rule_ids.reward_point_amount, 0.05)
        self.assertEqual(program.reward_ids.discount_mode, "per_point")
        self.assertEqual(program.reward_ids.discount, 1)
        _setup_cashback(self.env, company, config)
        self.assertEqual(self.env["loyalty.program"].search_count([("name", "=", PROGRAM)]), 1, "Runs once")

    def test_receipt_defaults(self):
        config = self.env["pos.config"].create({"name": "Overruns Default Test"})
        self.assertIn("7 days", config.to_return_policy)
        self.assertEqual(config.to_peso_discounts, "20,30,50")

    def test_branches_see_each_others_receipts(self):
        configs = self.env["pos.config"].create([{"name": "Overruns A"}, {"name": "Overruns B"}, {"name": "Overruns C"}])
        _link_branches(configs)
        for config in configs:
            self.assertEqual(config.trusted_config_ids, configs - config)
        self.assertIn("barcode", configs[0].to_return_policy)

    def test_invoice_qr_hidden(self):
        company = self.env.company
        company.point_of_sale_use_ticket_qr_code = True
        _hide_invoice_qr(company)
        self.assertFalse(company.point_of_sale_use_ticket_qr_code)
