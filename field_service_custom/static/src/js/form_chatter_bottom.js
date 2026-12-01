/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { SIZES } from "@web/core/ui/ui_service";
import { FormController } from "@web/views/form/form_controller";
import { FormRenderer } from "@web/views/form/form_renderer";

const MODEL = "account.move";

// Devolve um uiService que nunca reporta tela maior que XL.
// Assim os templates (layout e chatter) usam sempre o modo "tela menor".
function limitUiSize(ui) {
    return new Proxy(ui, {
        get(target, prop) {
            if (prop === "size") {
                return Math.min(target.size, SIZES.XL);
            }
            return Reflect.get(target, prop, target);
        },
    });
}

patch(FormController.prototype, "fsm_order_custom.FormControllerChatterBottom", {
    setup() {
        this._super(...arguments);
        if (this.props.resModel === MODEL && this.uiService) {
            this.uiService = limitUiSize(this.uiService);
        }
    },
    get className() {
        const result = this._super(...arguments);
        if (this.props.resModel === MODEL) {
            delete result["o_xxl_form_view h-100"];
        }
        return result;
    },
});

patch(FormRenderer.prototype, "fsm_order_custom.FormRendererChatterBottom", {
    setup() {
        this._super(...arguments);
        if (this.props.record.resModel === MODEL && this.uiService) {
            this.uiService = limitUiSize(this.uiService);
        }
    },
});