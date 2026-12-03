odoo.define('pos_order_mgmt.CopyOrderButton', function (require) {
    'use strict';
    console.log(">>> CopyOrderButton: módulo iniciado!");
    const { useListener } = require("@web/core/utils/hooks");
    const PosComponent = require('point_of_sale.PosComponent');
    const Registries = require('point_of_sale.Registries');

    class CopyOrderButton extends PosComponent {

        setup() {
            super.setup();
            console.log(">>> CopyOrderButton: setup executado!");
            useListener('click', this._onClick);
        }

        async _onClick() {
            const copyOrder = this.props.order;

            if (!copyOrder) {
                return;
            }

            const order = this._prepareOrderFromOrder(copyOrder);

            this.env.pos.set_order(order);
            order.trigger('change');

            this.showScreen('ProductScreen');
        }

        _prepareOrderFromOrder(copyOrder) {
            const pos = this.env.pos;

            // Cria um pedido completamente novo.
            const order = pos.add_new_order({ silent: true });

            // Copia o cliente.
            const partner = copyOrder.get_partner();

            if (partner) {
                order.set_partner(partner);
            }

            // Copia a posição fiscal.
            if (copyOrder.fiscal_position) {
                order.fiscal_position = copyOrder.fiscal_position;
                order.trigger('change');
            }

            // Copia os produtos e suas informações.
            this._prepareOrderlinesFromOrder(order, copyOrder);

            // Preserva a opção de faturamento quando disponível.
            order.set_to_invoice(
                copyOrder.is_to_invoice()
            );

            return order;
        }

        _prepareOrderlinesFromOrder(order, copyOrder) {
            copyOrder.get_orderlines().forEach(function (orderline) {
                const product = orderline.get_product();

                const lotLines = orderline.get_lot_lines() || [];

                const newPackLotLines = lotLines.map(function (lotLine) {
                    return {
                        lot_name: lotLine.lot_name,
                    };
                });

                order.add_product(product, {
                    price: orderline.get_unit_price(),
                    quantity: orderline.get_quantity(),
                    discount: orderline.get_discount(),
                    merge: false,
                    draftPackLotLines: {
                        modifiedPackLotLines: {},
                        newPackLotLines: newPackLotLines,
                    },
                });
            });
        }
    }

    CopyOrderButton.template = 'CopyOrderButton';

    Registries.Component.add(CopyOrderButton);
    console.log(">>> CopyOrderButton: registrando componente!");    
    return CopyOrderButton;
});