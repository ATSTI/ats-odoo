from odoo import api, models


class PosOrder(models.Model):
    _inherit = "pos.order"

    @api.model
    def _order_fields(self, ui_order):
        vals = super()._order_fields(ui_order)
        vals["cnpj_cpf"] = ui_order.get("cnpj_cpf") or False
        return vals

    # O CPF não passa mais pelo cadastro do consumidor anônimo
    def _setup_anonymous_consumer(self):
        return

    def _clear_anonymous_consumer(self):
        return