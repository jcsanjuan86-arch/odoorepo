"""Fill in the branch receipts and set up the cashback program for the Overruns registers."""

STORE = "Trendy Overruns Boutique"
# Same branch details as the Overruns website (trendy_overruns_website/models/website.py).
BRANCHES = {
    "lilac": ("Lilac", "106 Lilac St, Concepcion Dos, Marikina City, 1811 Metro Manila\nTel: 7720-5279"),
    "katipunan": ("Katipunan", "Ext, 226 Katipunan Ave, Project 4, Quezon City, 1800 Metro Manila\nTel: 7791-1976"),
    "tomas": ("Tomas Morato", "Corner Tomas Morato Ave, Diliman, Quezon City, Metro Manila\nTel: 7-944-6449"),
    "fairview": ("Fairview", "Lot 8, Blk 11, Dahlia Ave, West Fairview, Quezon City, Metro Manila\nTel: (02) 7254-0989"),
    "valenzuela": ("Valenzuela", "Unit 17-B, 2/F Valtown Center, Valenzuela\nTel: 8511-5559"),
}
PROGRAM = "Overruns Cashback Points"


def _overruns_configs(env):
    company = env["res.company"].search([("name", "ilike", "overruns")], limit=1)
    configs = env["pos.config"].search([("company_id", "=", company.id)]) if company else env["pos.config"]
    return company, configs


def post_init_hook(env):
    company, configs = _overruns_configs(env)
    for config in configs:
        key = next((k for k in BRANCHES if k in (config.name or "").lower()), None)
        vals = {"manual_discount": True}
        if key and not config.to_store_name:
            branch, address = BRANCHES[key]
            vals.update(to_store_name="%s – %s" % (STORE, branch), to_store_address=address)
        config.write(vals)
    _discount_precision(env)
    _unlink_branches(configs)
    _hide_invoice_qr(company)
    if configs:
        _setup_cashback(env, company, configs)


def _setup_cashback(env, company, configs):
    """Sales of P1,000 and up earn 5% back as points; 1 point = P1 off a later purchase."""
    Program = env["loyalty.program"].with_company(company)
    if Program.search([("name", "=", PROGRAM), ("company_id", "=", company.id)], limit=1):
        return
    program = Program.create({
        "name": PROGRAM, "program_type": "loyalty", "company_id": company.id,
        "applies_on": "both", "trigger": "auto", "pos_ok": True,
        "portal_point_name": "Points",
    })
    program.write({
        "pos_config_ids": [(6, 0, configs.ids)],
        "rule_ids": [(5, 0, 0), (0, 0, {
            "reward_point_mode": "money", "reward_point_amount": 0.05,
            "minimum_amount": 1000, "minimum_qty": 0,
        })],
        "reward_ids": [(5, 0, 0), (0, 0, {
            "reward_type": "discount", "discount_mode": "per_point", "discount": 1,
            "required_points": 1, "discount_applicability": "order",
        })],
    })


def _discount_precision(env):
    # Peso discounts are stored as a percentage: keep enough digits that P20 off stays P20.00.
    precision = env.ref("product.decimal_discount", raise_if_not_found=False)
    if precision and precision.digits < 6:
        precision.digits = 6


def _unlink_branches(configs):
    """Each register lists only its own sales; receipt-number lookups reach the other branches instead
    (see pos.order.search_paid_order_ids)."""
    for config in configs:
        shared = config.trusted_config_ids & (configs - config)
        if shared:
            config.trusted_config_ids = [(3, other.id) for other in shared]


def _barcode_policy_text(configs):
    for config in configs.filtered(lambda c: c.to_return_policy and "QR code" in c.to_return_policy):
        config.to_return_policy = config.to_return_policy.replace("QR code", "barcode")


def _hide_invoice_qr(company):
    """Overruns receipts carry only the receipt barcode, not Odoo's "Need an invoice?" QR code."""
    if company and company.point_of_sale_use_ticket_qr_code:
        company.point_of_sale_use_ticket_qr_code = False
