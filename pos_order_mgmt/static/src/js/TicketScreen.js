odoo.define('pos_order_mgmt.TicketScreen', function (require) {
    'use strict';

    const TicketScreen = require('point_of_sale.TicketScreen');
    const Registries = require('point_of_sale.Registries');

    const PosOrderMgmtTicketScreen = (TicketScreen) => class extends TicketScreen {

        onMounted() {
            this._filterByCurrentSession = Boolean(
                this.env.pos.searchOrdersByCurrentSession
            );

            // Consome a indicação da lupa.
            this.env.pos.searchOrdersByCurrentSession = false;

            if (this._filterByCurrentSession) {
                this._state.ui.filter = 'SYNCED';
                this._state.syncedOrders.currentPage = 1;
                this._state.ui.selectedSyncedOrderId = null;
            }

            return super.onMounted(...arguments);
        }

        _computeSyncedOrdersDomain() {
            const domain = super._computeSyncedOrdersDomain(...arguments);

            if (!this._filterByCurrentSession) {
                return domain;
            }

            return [
                ...domain,
                ['session_id', '=', this.env.pos.pos_session.id],
            ];
        }
    };

    Registries.Component.extend(
        TicketScreen,
        PosOrderMgmtTicketScreen
    );

    return PosOrderMgmtTicketScreen;
});