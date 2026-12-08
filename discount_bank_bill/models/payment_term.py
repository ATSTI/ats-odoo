# -*- coding: utf-8 -*- © 2026 Mauricio R. Silveira, ATSti
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models, _
from datetime import date, datetime
from odoo.exceptions import UserError

class AccountPaymentTerm(models.Model):
    _inherit = "account.payment.term"
    
    in_cash = fields.Boolean('À Vista com Desconto', default=False, help="Indica se o pagamento é à vista ou parcelado.")
    discount_perc = fields.Float('Percentual do Desconto', default=0.0, help="Indica o valor do desconto a ser aplicado no pagamento. Valido até a data de vencimento")
    annual = fields.Boolean('Anuidade', default=False, help="Indica se o pagamento possui anuidade.")
    annual_fee = fields.Char(
        'Anuidade Descrição', 
        help="Indica a descrição da anuidade do cartão de crédito, caso seja o caso. Ex: Anuidade do Cartão de Crédito",
    )

    @api.onchange('in_cash', 'line_ids', 'annual')
    def _onchange_annual_fee(self):
        for term in self:
            if term.annual:
                term.annual_fee = f"ANUIDADE DE {fields.Date.today().year} "
                if term.in_cash or len(term.line_ids) == 1:
                    term.annual_fee += "A VISTA"
                else:
                    term.annual_fee += f"EM {len(term.line_ids)}X"