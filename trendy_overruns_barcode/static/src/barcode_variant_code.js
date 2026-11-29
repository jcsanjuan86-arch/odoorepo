import BarcodeModel from "@stock_barcode/models/barcode_model";
import { rpc } from "@web/core/network/rpc";
import { patch } from "@web/core/utils/patch";

// Disloq labels carry variant codes such as 2608060227122-14 (product SKU + size/colour).
// The Barcode app only knows the product barcode, so translate the code before processing it.
const VARIANT_CODE = /^\S+-\d+$/;

async function productBarcodeFor(code) {
    try {
        return await rpc("/web/dataset/call_kw/trendy.overruns.variant.code/barcode_find", {
            model: "trendy.overruns.variant.code",
            method: "barcode_find",
            args: [code],
            kwargs: {},
        });
    } catch {
        return false;
    }
}

patch(BarcodeModel.prototype, {
    async processBarcode(barcode, options = {}) {
        if (typeof barcode === "string" && VARIANT_CODE.test(barcode.trim())) {
            barcode = (await productBarcodeFor(barcode.trim())) || barcode;
        }
        return super.processBarcode(barcode, options);
    },
});
