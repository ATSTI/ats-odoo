# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import api, fields, models
from datetime import datetime


class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'

    def lanca_sangria_reforco(self, journal_id, caixa, valor, cod_forma, cod_venda, partner_id, motivo=''):
        # Inseri no PDV a Entrada no CAIXA
        lancamento = 'Recebimento-%s-%s' %(caixa, journal_id.name)
        if cod_venda == 0:
            lancamento = motivo
        if cod_venda == 1:
            lancamento = motivo
            valor = valor * (-1)
        hj = datetime.now()
        hj = datetime.strftime(hj,'%Y-%m-%d %H:%M:%S')
        session_id = self.env['pos.session'].sudo().search([('name', 'ilike', caixa)])
        for ses in session_id:
            vals = {
                'date': hj,
                'amount': valor,
                'name': str(cod_forma) + caixa,
                'ref': lancamento,
            }
            if partner_id:
                vals['partner_id'] = partner_id.id
            ja_importou = self.env['account.bank.statement.line'].search([
                ('name', '=', str(cod_forma) + caixa)
            ])
            if ja_importou:
                continue

            # No Odoo 16, o extrato do caixa da sessão fica em cash_register_id
            stt = ses.cash_register_id
            if stt and stt.journal_id.id == journal_id.id:
                vals['statement_id'] = stt.id
                vals['journal_id'] = stt.journal_id.id
                vals['payment_ref'] = motivo or lancamento
                try:
                    self.env['account.bank.statement.line'].sudo().create(vals)
                except Exception:
                    pass

    def baixa_pagamentos(self, move_line_id, journal_id, caixa, valor, cod_forma, juros):
        invoices = move_line_id.move_id
        if move_line_id.amount_residual > valor and ((move_line_id.amount_residual - valor) > 0.01):
            baixar_tudo = 'open'
        else:
            baixar_tudo = 'reconcile'

        payment_type = 'inbound'

        # Busca a primeira linha de método de pagamento de entrada configurada no diário
        method_line = journal_id.inbound_payment_method_line_ids[:1]
        if not method_line:
            # Fallback para o método manual padrão do Odoo caso o diário não tenha linha configurada
            manual_method = self.env.ref('account.account_payment_method_manual_in', raise_if_not_found=False)
            payment_method_id = manual_method.id if manual_method else False
            payment_method_line_id = False
        else:
            payment_method_line_id = method_line.id
            payment_method_id = method_line.payment_method_id.id

        conta_juros = ''
        juros_desc = ''
        if juros:
            cc = self.env['account.account'].search([
                    ('name', 'ilike', 'Juros Recebidos'),
                    ('company_id', '=', journal_id.company_id.id),
            ])
            conta_juros = cc.id
            juros_desc = 'Juros recebido %s - %s' %(move_line_id.partner_id.name, move_line_id.name or '')

        apr = self.env['account.payment.register']
        to_process = []
        payment_vals = {
            'date': datetime.now(),
            'amount': valor,
            'payment_type': payment_type,
            'partner_type': 'customer',
            'ref': invoices.name,
            'journal_id': journal_id.id,
            'currency_id': journal_id.company_id.currency_id.id,
            'partner_id': move_line_id.partner_id.id,
            'payment_method_line_id': payment_method_line_id,
            'payment_method_id': payment_method_id,
            'destination_account_id': move_line_id.account_id.id,
        }

        if juros and baixar_tudo == 'reconcile':
            payment_vals['write_off_line_vals'] = {
                'name': juros_desc,
                'amount': juros,
                'account_id': conta_juros,
            }

        to_process.append({
            'create_vals': payment_vals,
            'to_reconcile': move_line_id,
            'batch': invoices,
        })

        apr._init_payments(to_process, edit_mode=True)
        apr._post_payments(to_process, edit_mode=True)
        apr._reconcile_payments(to_process, edit_mode=True)

        """
        # TODO - Funciona sem o Juros

        ap_id = self.env['account.payment'].create(vals)
        ap_id.write({'reconciled_invoice_ids': [(4, invoices.id)]})
        ap_id.action_post()
        invoices.ensure_one()
        lines = ap_id.move_id.line_ids.filtered(lambda line: line.account_id.user_type_id.type in ('receivable', 'payable'))
        lines += invoices.line_ids.filtered(lambda line: line.account_id == lines[0].account_id and not line.reconciled)
        lines.reconcile()
        """
        # coloco o valor no PDV como uma entrada
        # pra nao dar diferenca no caixa
        #self.lanca_sangria_reforco(journal_id, caixa, valor+juros, cod_forma, cod_forma, move_line_id.partner_id, invoices.name)
