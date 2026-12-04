import { patch } from "@web/core/utils/patch";
import { SearchBar } from "@point_of_sale/app/screens/ticket_screen/search_bar/search_bar";
import { TicketScreen } from "@point_of_sale/app/screens/ticket_screen/ticket_screen";

// Receipt numbers look like 262-3-000001 (that is what the receipt barcode holds).
const RECEIPT_NUMBER = /^\d+-\d+-\d+$/;
// A scan lands after whatever was already in the box (Odoo pre-fills the current customer's name).
const SCANNED_RECEIPT = /(\d+-\d+-\d+)$/;

patch(SearchBar.prototype, {
    /** A scanned receipt barcode (number + Enter) always searches paid orders by receipt number. */
    onSearchInputKeyup(event) {
        const term = ((this.state.searchInput || "").trim().match(SCANNED_RECEIPT) || [])[1];
        if (event.key === "Enter" && term) {
            this.state.searchInput = term;
            const fieldId = this.searchFieldsList.indexOf("RECEIPT_NUMBER");
            if (fieldId !== -1) {
                this.state.selectedSearchFieldId = fieldId;
            }
            if (this.filterOptionsList.includes("SYNCED") && this.state.selectedFilter !== "SYNCED") {
                this.state.selectedFilter = "SYNCED";
                this.props.onFilterSelected("SYNCED");
            }
        }
        return super.onSearchInputKeyup(...arguments);
    },
});

patch(TicketScreen.prototype, {
    /** When a receipt number matches exactly one sale, open it so the cashier can pick the items. */
    async onSearch(search) {
        const result = await super.onSearch(...arguments);
        const term = (search?.searchTerm || "").trim();
        if (search?.fieldName === "RECEIPT_NUMBER" && RECEIPT_NUMBER.test(term)) {
            const matches = this.getFilteredOrderList().filter((order) => order.pos_reference?.endsWith(term));
            if (matches.length === 1) {
                this.onClickOrder(matches[0]);
            }
        }
        return result;
    },
});
