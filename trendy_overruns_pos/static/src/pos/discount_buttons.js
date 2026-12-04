import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { ControlButtons } from "@point_of_sale/app/screens/product_screen/control_buttons/control_buttons";
import { NumberPopup } from "@point_of_sale/app/components/popups/number_popup/number_popup";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";

patch(ControlButtons.prototype, {
    get toPesoDiscounts() {
        return (this.pos.config.to_peso_discounts || "")
            .split(",")
            .map((v) => parseFloat(v))
            .filter((v) => v > 0);
    },
    /** Take `amount` pesos off each piece of the selected item (stored as a line discount %). */
    toApplyPesoDiscount(amount) {
        const line = this.currentOrder?.getSelectedOrderline();
        if (!line || !line.isDiscountable() || line.getQuantity() <= 0) {
            this.notification.add(_t("Select the item to discount first."), { type: "warning" });
            return;
        }
        const price = line.priceUnitInclNoDiscount;
        if (!(price > 0) || amount > price) {
            this.notification.add(_t("The discount is more than the item's price."), { type: "danger" });
            return;
        }
        line.setDiscount((amount / price) * 100);
    },
    async toManualPesoDiscount() {
        const value = await makeAwaitable(this.dialog, NumberPopup, {
            title: _t("Peso discount per piece"),
            placeholder: _t("e.g. 25"),
            confirmButtonLabel: _t("Apply"),
        });
        const amount = parseFloat(value);
        if (amount > 0) {
            this.toApplyPesoDiscount(amount);
        }
    },
});
