/* Copyright 2018 Tecnativa - David Vidal
 * Copyright 2023 Aures Tic - Jose Zambudio
 * License LGPL-3.0 or later
 */

odoo.define("pos_order_mgmt.models", function (require) {
    "use strict";

    const { Order, Orderline } = require("point_of_sale.models");
    const Registries = require("point_of_sale.Registries");
    const field_utils = require("web.field_utils");

    // Extend POS Order
    const PosOrderMgmtOrder = (Order) =>
        class extends Order {
            init_from_JSON(json) {
                super.init_from_JSON(...arguments);
                this.returned_order_id = json.returned_order_id;
            }

            export_as_JSON() {
                const json = super.export_as_JSON(...arguments);
                json.returned_order_id = this.returned_order_id;
                return json;
            }

            export_for_printing() {
                const result = super.export_for_printing(...arguments);
                result.returned_order_id = this.returned_order_id;
                return result;
            }
        };

    Registries.Model.extend(Order, PosOrderMgmtOrder);

    // Extend POS Orderline
    const PosOrderMgmtOrderline = (Orderline) =>
        class extends Orderline {
            set_quantity(quantity, keep_price) {
                if (quantity !== "remove") {
                    quantity =
                        typeof quantity === "number"
                            ? quantity
                            : field_utils.parse.float(String(quantity)) || 0;

                    if (this.returned_orderline_id) {
                        quantity = Math.abs(quantity) * -1;
                    }
                }

                return super.set_quantity(quantity, keep_price);
            }
        };

    Registries.Model.extend(Orderline, PosOrderMgmtOrderline);
});