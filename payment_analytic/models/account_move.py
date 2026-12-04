# -*- coding: utf-8 -*- © 2017 Carlos R. Silveira, ATSti
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models, _
from datetime import date, datetime
from odoo.exceptions import UserError

class AccountMove(models.Model):
    _inherit = 'account.move'
    
    active_analytic = fields.Boolean('Rateio Analítico', default=True)
    
    def action_confirma_parcela(self):
        valor_total = 0
        for prc in self.parcela_ids:
            valor_total += prc.valor
        if round(self.amount_total, 2) != round(valor_total, 2):
            raise UserError(_(f"Valor da soma das parcelas: {str(valor_total)}, diferente do valor total: {str(self.amount_total)}.")) 
        if self.num_parcela > 0:
            date_due = False
            parcelas = []
            for prc in self.parcela_ids:
                # a data de vencimento da fatura sera o ultimo vencimento
                date_due = prc.data_vencimento
            if date_due:
                self.update({'invoice_date_due': date_due})
            sign = 1                
            for prc in self.parcela_ids:
                valor_cre = 0
                valor_deb = 0
                if self.move_type == "in_invoice":
                    valor_cre = prc.valor
                if self.move_type == "out_invoice":
                    valor_deb = prc.valor  

                if self.active_analytic:
                    analytic_distribution = {}

                    for distribution in self.invoice_line_ids.mapped('analytic_distribution'):
                        if distribution:
                            analytic_distribution.update(distribution)

                analytic_distribution = analytic_distribution or False

                for line in self.line_ids:
                    if line.account_type in ('asset_receivable', 'liability_payable'):
                        sign = 1 if line.balance > 0.0 else -1
                        conta_lancamento = line.account_id

                        line.with_context(
                            check_move_validity=False,
                            dynamic_unlink=True
                        ).unlink()

                product_name = self.invoice_line_ids.mapped('product_id.name')[0] if len(self.invoice_line_ids) == 1 else ''

                create_method = {
                        'name': prc.numero_fatura,
                        'product_name': product_name,
                        'debit': valor_deb if valor_deb else 0.0,
                        'credit': -valor_cre if valor_cre else 0.0,
                        'balance': valor_deb if valor_deb else -valor_cre,
                        'quantity': 1.0,
                        'amount_currency': sign * prc.valor,
                        'date_maturity': prc.data_vencimento,
                        'move_id': self.id,
                        'currency_id': self.currency_id.id,
                        'account_id': conta_lancamento.id,
                        'general_account_id': self.line_ids[0].account_id.id,
                        'partner_id': self.commercial_partner_id.id,
                        'payment_mode_id': prc.payment_mode_id.id or self.payment_mode_id.id or False,
                        'analytic_distribution': analytic_distribution,
                }
                parcelas.append(create_method)
            self.env['account.move.line'].with_context(check_move_validity=False,dynamic_unlink=True).create(parcelas)


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    product_name = fields.Char(string="Nome do Produto")
    general_account_id = fields.Many2one('account.account', string='Conta Financeira', ondelete='restrict')