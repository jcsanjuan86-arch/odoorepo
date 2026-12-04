import { patch } from "@web/core/utils/patch";
import { PosOrder } from "@point_of_sale/app/models/pos_order";
import { OrderReceipt } from "@point_of_sale/app/screens/receipt_screen/receipt/order_receipt";
import { generateQRCodeDataUrl } from "@point_of_sale/utils";

patch(PosOrder.prototype, {
    // Receipts show the cashier's full name, not only the first word.
    getCashierName() {
        return this.employee_id?.name || this.user_id?.name || super.getCashierName(...arguments);
    },
    get toIsRefund() {
        return Boolean(this.isRefund || this.lines.some((line) => line.refunded_orderline_id));
    },
    get toTotalQty() {
        return this.lines
            .filter((line) => line.product_id?.type === "consu")
            .reduce((total, line) => total + line.getQuantity(), 0);
    },
});

patch(OrderReceipt.prototype, {
    // Scanned or typed into Refund > search, the receipt number finds this sale for an exchange.
    get toReturnQr() {
        return this.order.pos_reference ? generateQRCodeDataUrl(this.order.pos_reference) : false;
    },
});
