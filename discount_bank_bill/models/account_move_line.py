# -*- coding: utf-8 -*- © 2026 Mauricio R. Silveira, ATSti
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models, _
from datetime import date, datetime
from odoo.exceptions import UserError

class AccountMove(models.Model):
    _inherit = "account.move"

class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    def send_payment(self):
        res = super().send_payment()

        payment_term = self.move_id.invoice_payment_term_id
        
        if payment_term.in_cash and payment_term.discount_perc > 0.0:
            discount_perc = payment_term.discount_perc or self.boleto_discount_perc
            valor_desconto = self.currency_id.round(
                self.debit * (discount_perc / 100),
            )
            percentual_formatado = f"{discount_perc:.2f}".replace(
                ".", ","
            )
            desconto_formatado = f"{valor_desconto:.2f}".replace(".", ",")
            vencimento_formatado = self.date_maturity.strftime("%d/%m/%Y")
            instrucao_desconto_vencimento = (
                f"CONCEDER DESCONTO DE {percentual_formatado}% "
                f"ATÉ O VENCIMENTO EM {vencimento_formatado} "
                f"(R${desconto_formatado})"
            )
            for boleto in res:
                boleto["instrucao5"] = instrucao_desconto_vencimento

        if payment_term.annual_fee:
            for boleto in res:
                boleto["instrucao6"] = payment_term.annual_fee

        return res