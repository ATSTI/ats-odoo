# -*- coding: utf-8 -*-
# © 2017 Trustcode
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import fields, models, api
from odoo.addons import decimal_precision as dp


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    discount_type = fields.Selection(
        [('percent', 'Percentual'),
         ('amount', 'Quantia')],
        string='Tipo de Desconto',
        readonly=True,
        states={'draft': [('readonly', False)],
                'sent': [('readonly', False)]},
        default='percent')

    discount_value = fields.Float(
        string='Desconto',
        readonly=True,
        states={'draft': [('readonly', False)],
                'sent': [('readonly', False)]})

    @api.onchange('discount_type', 'discount_value')
    def _onchange_discount_value(self):
        self.update_discount_lines()

    @api.depends('order_line.price_total',
                 'order_line.price_subtotal',
                 'order_line.valor_bruto',
                 'order_line.valor_desconto',
                 'order_line.discount')
    def _amount_all(self):
        precision_money = dp.get_precision('Product Price')(self._cr)[1]
        super(PurchaseOrder, self)._amount_all()

        for order in self:
            lines = order.order_line
            price_total = sum(l.price_total for l in lines)
            price_subtotal = sum(l.price_subtotal for l in lines)
            total_desconto = sum(
                round((l.discount or 0.0) / 100 * l.valor_bruto,
                      precision_money)
                for l in lines)

            order.update({
                'total_tax': price_total - price_subtotal,
                'total_desconto': total_desconto,
                'total_bruto': sum(l.valor_bruto for l in lines),
                # total COM impostos (IPI, ICMS ST, etc.)
                'amount_total': price_total,
            })

    def get_balance_line(self):
        for item in reversed(self.order_line):
            if item.valor_bruto:
                return item

    @api.multi
    def update_discount_lines(self):
        precision_discount = dp.get_precision('Discount')(self._cr)[1]
        precision_money = dp.get_precision('Product Price')(self._cr)[1]

        for order in self:
            # sem desconto geral: limpa o desconto de todos os itens
            if not order.discount_value:
                for line in order.order_line:
                    line.discount = 0.0
                continue

            lines = order.order_line.filtered(lambda l: l.valor_bruto)
            total_bruto = sum(l.valor_bruto for l in lines)
            if not lines or not total_bruto:
                continue

            # valor total de desconto desejado, sempre sobre o bruto
            if order.discount_type == 'percent':
                total_desc = round(
                    total_bruto * order.discount_value / 100,
                    precision_money)
            else:
                total_desc = order.discount_value

            # limites: entre 0 e o valor bruto
            total_desc = max(0.0, min(total_desc, total_bruto))

            discount_percent = round(
                total_desc / total_bruto * 100, precision_discount)

            balance_line = order.get_balance_line()

            # itens sem valor bruto não recebem desconto
            for line in order.order_line - lines:
                line.discount = 0.0

            # todos os itens (menos o de balanço) recebem o mesmo percentual
            desc_outros = 0.0
            for line in lines.filtered(lambda l: l != balance_line):
                line.discount = discount_percent
                desc_outros += round(
                    discount_percent / 100 * line.valor_bruto,
                    precision_money)

            # o item de balanço absorve o resíduo de arredondamento
            balance_percent = (
                (total_desc - desc_outros) / balance_line.valor_bruto * 100)
            balance_line.discount = max(
                0.0, min(round(balance_percent, precision_discount), 100.0))