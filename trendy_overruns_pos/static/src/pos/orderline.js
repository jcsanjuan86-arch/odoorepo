import { patch } from "@web/core/utils/patch";
import { PosOrderline } from "@point_of_sale/app/models/pos_order_line";

const peso = (amount) => `₱${Math.abs(amount).toLocaleString("en-PH", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

patch(PosOrderline.prototype, {
    /** Peso discounts are stored as an odd percentage; whole numbers are real percent discounts. */
    get toIsPesoDiscount() {
        const discount = this.getDiscount();
        return Boolean(discount) && Math.abs(discount - Math.round(discount)) >= 1e-6;
    },
    /** "10%" for a percent discount, "₱20.00" (per piece) for the peso buttons. */
    get toDiscountLabel() {
        const discount = this.getDiscount();
        if (!discount) {
            return "";
        }
        if (!this.toIsPesoDiscount) {
            return `${Math.round(discount)}%`;
        }
        return peso((this.priceUnitInclNoDiscount * discount) / 100);
    },
    /** Order line / receipt text: "₱20.00 off each (₱80.00 total)" or "10% discount off on 1,196.00". */
    toDiscountText(noDiscountPrice) {
        if (!this.toIsPesoDiscount) {
            return `${this.toDiscountLabel} discount off on ${noDiscountPrice}`;
        }
        const qty = Math.abs(this.getQuantity());
        const each = (this.priceUnitInclNoDiscount * this.getDiscount()) / 100;
        return qty === 1
            ? `${this.toDiscountLabel} off`
            : `${this.toDiscountLabel} off each (${peso(each * qty)} total)`;
    },
});
