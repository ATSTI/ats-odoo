odoo.define('pos_order_mgmt.SearchOrdersButton', function (require) {
    'use strict';

    const PosComponent = require('point_of_sale.PosComponent');
    const Registries = require('point_of_sale.Registries');

    class SearchOrdersButton extends PosComponent {
        onClick() {
            if (this.env.pos) {
                // Indica que a TicketScreen foi aberta pela lupa.
                this.env.pos.searchOrdersByCurrentSession = true;
                this.showScreen('TicketScreen');
            }
        }
    }

    SearchOrdersButton.template = 'SearchOrdersButton';

    Registries.Component.add(SearchOrdersButton);

    return SearchOrdersButton;
});