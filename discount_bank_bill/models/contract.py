from odoo import models
from datetime import date, timedelta

class ContractContract(models.Model):
    _inherit = 'contract.contract'

    def _recurring_create_invoice(self, date_ref=False):
        # substitui tudo pra nao passar pelo l10n_br_contract
        # pois, temos contrato sem operacao
        invoices_values = self._prepare_recurring_invoices_values(date_ref)
        moves = self.env["account.move"].create(invoices_values)
        self._add_contract_origin(moves)
        self._invoice_followers(moves)
        self._compute_recurring_next_date()
        for move in moves:
            # if move.fiscal_document_id:
            #     move.fiscal_document_id._onchange_document_serie_id()
            #     move.fiscal_document_id._onchange_company_id()
            #     move._onchange_invoice_line_ids()
            if move.amount_total > 0.01:
                move.action_post()
        return moves

    def cron_gerar_boletos(self):
        data_fatura = date.today()
        data_fatura = data_fatura - timedelta(days=10)
        invoices = self.env['account.move'].search([
            ("payment_mode_id.payment_mode_domain", "=", "boleto"),
            ("state", "=", "posted"),
            ("invoice_date", ">", data_fatura)
        ])
        for invoice in invoices:            
            if invoice.amount_total > 0.01:
                if invoice.payment_mode_id.payment_mode_domain == "boleto":
                    if invoice.payment_mode_id.fixed_journal_id:
                        # se banco inter, a action abaixo faz o necessario
                        if invoice.payment_mode_id.fixed_journal_id.bank_id.code_bc == "077":
                            invoice.action_pdf_boleto()
                        else:
                            file_name = invoice.partner_id.name
                            file_name = '_'.join(file_name.split())
                            tem_boleto = self.env["ir.attachment"].search([
                                ("name", "like", file_name[:40]),
                                ("res_model", "=", "account.move"),
                                ("res_id", "=", invoice.id),
                            ])
                            if not tem_boleto:
                                invoice.generate_boleto_pdf()
       