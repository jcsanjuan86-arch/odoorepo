import base64
import io
from collections import defaultdict
from datetime import datetime, time, timedelta

import pytz

from odoo import _, fields, models
from odoo.exceptions import UserError

try:
    import xlsxwriter
    from xlsxwriter.utility import xl_col_to_name, xl_rowcol_to_cell
except ImportError:  # pragma: no cover - xlsxwriter ships with Odoo
    xlsxwriter = None

# Rows of the daily table, in the order of the accounting working file.
METHODS = ["Cash", "Credit card", "Debit card", "E-wallet", "Others"]


def method_bucket(method):
    """Which column of the working file a POS payment method belongs to."""
    name = (method.name or "").lower()
    if method.is_cash_count or "cash" in name:
        return "Cash"
    if "debit" in name:
        return "Debit card"
    if "credit" in name:
        return "Credit card"
    if "wallet" in name or "gcash" in name or "maya" in name:
        return "E-wallet"
    return "Others"


def branch_label(config):
    """'Overruns Lilac POS' -> 'Lilac'."""
    label = config.name or ""
    for word in ("Overruns", "POS"):
        label = label.replace(word, "")
    return " ".join(label.split()) or config.name


class TrendyBranchSalesReport(models.TransientModel):
    _name = "trendy.branch.sales.report"
    _description = "Overruns branch sales report (Excel)"

    def _default_from(self):
        return fields.Date.context_today(self).replace(day=1)

    def _default_configs(self):
        return self.env["pos.config"].search([("company_id", "=", self.env.company.id)])

    date_from = fields.Date(required=True, default=_default_from)
    date_to = fields.Date(required=True, default=fields.Date.context_today)
    config_ids = fields.Many2many("pos.config", string="Branches", default=_default_configs)

    # ------------------------------------------------------------------ data
    def _local_bounds(self):
        tz = pytz.timezone(self.env.user.tz or "Asia/Manila")
        start = tz.localize(datetime.combine(self.date_from, time.min)).astimezone(pytz.utc)
        end = tz.localize(datetime.combine(self.date_to + timedelta(days=1), time.min)).astimezone(pytz.utc)
        return tz, start.replace(tzinfo=None), end.replace(tzinfo=None)

    def _collect(self):
        """{branch: {date: {row: amount}}} plus the branches in display order.

        Rows: the payment-method rows, Refunds (refund orders, negative), and
        Cashback/Discount (line discounts plus cashback reward lines, positive).
        Deposited = net cash, Online = net non-cash.
        """
        self.ensure_one()
        tz, start, end = self._local_bounds()
        configs = self.config_ids or self._default_configs()
        orders = self.env["pos.order"].search([
            ("config_id", "in", configs.ids),
            ("state", "in", ("paid", "done", "invoiced")),
            ("date_order", ">=", start),
            ("date_order", "<", end),
        ])
        data = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
        for order in orders:
            branch = branch_label(order.config_id)
            day = pytz.utc.localize(order.date_order).astimezone(tz).date()
            cell = data[branch][day]
            refund = order.currency_id.compare_amounts(order.amount_total, 0) < 0
            for payment in order.payment_ids:
                bucket = method_bucket(payment.payment_method_id)
                cell["deposited" if bucket == "Cash" else "online"] += payment.amount
                cell["Refunds" if refund else bucket] += payment.amount
            if refund:
                continue
            for line in order.lines:
                if getattr(line, "is_reward_line", False):
                    cell["Cashback/Discount"] -= line.price_subtotal_incl
                elif line.discount:
                    cell["Cashback/Discount"] += line.price_unit * line.qty * line.discount / 100
        branches = [branch_label(c) for c in configs.sorted("id")]
        return data, list(dict.fromkeys(branches))

    # ----------------------------------------------------------------- excel
    def _weeks(self):
        """Monday-to-Sunday weeks covering the period, clipped to it."""
        weeks, day = [], self.date_from
        while day <= self.date_to:
            end = min(day + timedelta(days=6 - day.weekday()), self.date_to)
            weeks.append((day, end))
            day = end + timedelta(days=1)
        return weeks

    def _build_xlsx(self):
        data, branches = self._collect()
        days = [self.date_from + timedelta(days=i) for i in range((self.date_to - self.date_from).days + 1)]
        used = {m for b in data.values() for c in b.values() for m, v in c.items() if v}
        methods = [m for m in METHODS if m != "Others" or "Others" in used]

        out = io.BytesIO()
        book = xlsxwriter.Workbook(out, {"in_memory": True})
        title = book.add_format({"bold": True, "font_size": 14})
        head = book.add_format({"bold": True, "bg_color": "#714B67", "font_color": "white", "border": 1, "align": "center"})
        label = book.add_format({"bold": True, "border": 1})
        money = book.add_format({"num_format": "#,##0.00", "border": 1})
        bold_money = book.add_format({"num_format": "#,##0.00", "border": 1, "bold": True, "bg_color": "#F3E9F0"})
        period = "%s to %s" % (self.date_from.strftime("%b %d, %Y"), self.date_to.strftime("%b %d, %Y"))

        def total(branch, row, span):
            return sum(data[branch][d].get(row, 0.0) for d in span)

        # Weekly summary --------------------------------------------------
        ws = book.add_worksheet("Weekly")
        ws.set_column(0, 0, 16)
        ws.set_column(1, 10, 15)
        ws.write(0, 0, "TRENDY OVERRUNS - WEEKLY SALES REPORT", title)
        ws.write(1, 0, period)
        grand = sum(total(b, r, days) for b in branches for r in methods + ["Refunds"])
        ws.write(2, 0, "TOTAL SALES", label)
        ws.write(2, 1, grand, bold_money)
        cols = methods + ["Refunds", "Weekly Sales", "Deposited Amount", "Online Payment", "Cashback/Discount"]
        row = 4
        for n, (w_from, w_to) in enumerate(self._weeks(), 1):
            span = [d for d in days if w_from <= d <= w_to]
            ws.write(row, 0, "WEEK %d (%s - %s)" % (n, w_from.strftime("%b %d"), w_to.strftime("%b %d, %Y")), title)
            row += 1
            ws.write(row, 0, "Branch", head)
            for c, name in enumerate(cols, 1):
                ws.write(row, c, name, head)
            first = row + 1
            for branch in branches:
                row += 1
                vals = [total(branch, m, span) for m in methods] + [total(branch, "Refunds", span)]
                vals += [sum(vals), total(branch, "deposited", span), total(branch, "online", span),
                         total(branch, "Cashback/Discount", span)]
                ws.write(row, 0, branch, label)
                for c, v in enumerate(vals, 1):
                    ws.write_number(row, c, v, money)
            row += 1
            ws.write(row, 0, "Total", label)
            for c in range(1, len(cols) + 1):
                col = xl_col_to_name(c)
                ws.write_formula(row, c, "=SUM(%s%d:%s%d)" % (col, first + 1, col, row), bold_money)
            row += 3

        # Daily per branch ------------------------------------------------
        ws = book.add_worksheet("Daily")
        ws.set_column(0, 0, 18)
        ws.set_column(1, len(days) + 1, 11)
        ws.write(0, 0, "TRENDY OVERRUNS - DAILY SALES PER BRANCH", title)
        ws.write(1, 0, period)
        rows = methods + ["Refunds", "Cashback/Discount", "Total"]
        row = 3
        for branch in branches:
            ws.write(row, 0, branch, title)
            ws.write(row, 1, sum(total(branch, r, days) for r in methods + ["Refunds"]), bold_money)
            row += 1
            ws.write(row, 0, branch, head)
            for c, d in enumerate(days, 1):
                ws.write(row, c, d.strftime("%b %d") if len(days) > 31 or d.day == 1 else d.day, head)
            ws.write(row, len(days) + 1, "TOTAL", head)
            for name in rows:
                row += 1
                ws.write(row, 0, name, label)
                for c, d in enumerate(days, 1):
                    if name == "Total":
                        v = sum(data[branch][d].get(r, 0.0) for r in methods + ["Refunds"])
                    else:
                        v = data[branch][d].get(name, 0.0)
                    ws.write_number(row, c, v, bold_money if name == "Total" else money)
                first, last = (xl_rowcol_to_cell(row, c) for c in (1, len(days)))
                ws.write_formula(row, len(days) + 1, "=SUM(%s:%s)" % (first, last), bold_money)
            row += 3
        book.close()
        return out.getvalue()

    def action_export(self):
        self.ensure_one()
        if self.date_to < self.date_from:
            raise UserError(_("The end date is before the start date."))
        if xlsxwriter is None:
            raise UserError(_("The xlsxwriter library is not installed on the server."))
        name = "Overruns Sales %s to %s.xlsx" % (self.date_from, self.date_to)
        attachment = self.env["ir.attachment"].create({
            "name": name,
            "datas": base64.b64encode(self._build_xlsx()),
            "res_model": self._name,
            "res_id": self.id,
            "mimetype": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        })
        return {
            "type": "ir.actions.act_url",
            "url": "/web/content/%d?download=true" % attachment.id,
            "target": "self",
        }
