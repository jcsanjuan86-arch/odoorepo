import { patch } from "@web/core/utils/patch";
import { PosOrderline } from "@point_of_sale/app/models/pos_order_line";

patch(PosOrderline.prototype, {
    /** "10%" for a percent discount, "P20.00" for the peso buttons (stored as an odd percentage). */
    get toDiscountLabel() {
        const discount = this.getDiscount();
        if (!discount) {
            return "";
        }
        if (Math.abs(discount - Math.round(discount)) < 1e-6) {
            return `${Math.round(discount)}%`;
        }
        return `₱${Math.abs((this.priceUnitInclNoDiscount * discount) / 100).toFixed(2)}`;
    },
});
