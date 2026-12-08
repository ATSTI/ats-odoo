# -*- coding: utf-8 -*- © 2026 Mauricio R. Silveira, ATSti
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models, _
from datetime import date, datetime
from odoo.exceptions import UserError

class AccountPaymentLine(models.Model):
    _inherit = "account.payment.line"

    def _prepare_bank_line_banco_brasil(self, cnab_config, linhas_pagamentos):
        payment_term = self.move_id.invoice_payment_term_id 
        if payment_term and payment_term.in_cash:
            if payment_term.discount_perc > 0.0:
                # data_desconto = Data limite para concessão do desconto
                # deve ser menor que a data de vencimento do titulo
                # Data de vencimento da fatura portanto
                linhas_pagamentos["data_desconto"] = self.move_id.invoice_date_due.strftime("%d/%m/%y")
                # Valor do desconto a ser concedido
                # Calculado com bas eno percentual do termo de pagamento
                linhas_pagamentos["valor_desconto"] = self.company_currency_id.round((payment_term.discount_perc/100) * self.amount_currency)
                self.discount_value = linhas_pagamentos["valor_desconto"]
        self._prepare_cod_primeira_instrucao_protest(cnab_config, linhas_pagamentos)