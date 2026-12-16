# -*- coding: utf-8 -*-

import logging

from odoo import api, fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

# IDs de contract.tag (confira se são os mesmos em todos os ambientes)
TAG_ESCALONADA = 2
MULTIPLICADORES_FIXOS = {3: 50, 4: 60}
LIMITE_POR_EXECUCAO = 50
DATA_INICIAL = '2026-07-01 00:00:00'


class AccountMove(models.Model):
    _inherit = 'account.move'

    email_send = fields.Boolean(string="Email enviado")
    move_tag_ids = fields.Many2many(comodel_name="contract.tag", string="Marcadores")

    # Campo relacionado ao website do parceiro, armazenado no banco e somente leitura.
    partner_website = fields.Char(
        string="Website do Cliente",
        related="partner_id.website",
        store=True,
        readonly=True,
        help="Espelha o campo Website do parceiro e persiste no registro da fatura.",
    )

    # FATURAMENTO PRODUTORES

    @api.model
    def _get_billing_producer_domain(self):
        """Confirma cotações em rascunho e lança a fatura correspondente.

        Cada cotação é isolada em um savepoint: se qualquer etapa falhar,
        a confirmação e as alterações na fatura são desfeitas juntas.
        """
        cotacoes = self.env['sale.order'].search([
            ('state', '=', 'draft'),
            ('create_date', '>=', DATA_INICIAL),
        ], order='create_date, id')

        processadas = []
        for sale in cotacoes:
            # Conta só os sucessos, para que falhas antigas não travem a fila
            if len(processadas) >= LIMITE_POR_EXECUCAO:
                break
            try:
                with self.env.cr.savepoint():
                    processadas.append(self._faturar_cotacao(sale))
            except Exception as e:
                _logger.warning(
                    "Erro na cotação %s (%s): %s",
                    sale.name, sale.partner_id.name, e,
                    exc_info=True,
                )

        if processadas:
            _logger.info("Faturamento produtores:\n%s", '\n'.join(processadas))

    def _faturar_cotacao(self, sale):
        """Processa uma cotação e retorna o resumo para o log."""
        # Valida a fatura ANTES de confirmar a cotação
        fatura = self.search([
            ('state', '=', 'draft'),
            ('move_type', '=', 'out_invoice'),
            ('partner_id', '=', sale.partner_id.id),
            ('company_id', '=', sale.company_id.id),
        ], order='id', limit=1)
        if not fatura:
            _logger.info("Cliente sem fatura em rascunho.")

            raise UserError("Cliente sem fatura em rascunho.")

        linha = fatura.invoice_line_ids.filtered(
            lambda l: l.product_id and l.account_id
        )[:1]
        if not linha:
            _logger.info("Fatura ID %s sem linha com produto e conta." % fatura.id)
            raise UserError(
                "Fatura ID %s sem linha com produto e conta." % fatura.id
            )

        sale.action_confirm()

        total = sale.amount_total
        multiplicador = self._obter_multiplicador(fatura.move_tag_ids.ids, total)

        # Os valores são lidos da linha antiga antes de ela ser removida
        nova_linha = {
            'product_id': linha.product_id.id,
            'name': linha.product_id.name,
            'quantity': 1,
            'price_unit': total * multiplicador,
            'account_id': linha.account_id.id,
            'tax_ids': [(6, 0, linha.tax_ids.ids)],
        }
        fatura.write({'invoice_line_ids': [(5, 0, 0), (0, 0, nova_linha)]})
        fatura.action_post()

        return "Confirmada: %s - %s | Fatura: %s - %s (mult.=%s)" % (
            sale.name,
            sale.partner_id.name[:20],
            fatura.name,
            fatura.state,
            multiplicador,
        )

    @api.model
    def _obter_multiplicador(self, tag_ids, total):
        if TAG_ESCALONADA in tag_ids:
            if total == 1:
                return 95
            if total in (2, 3, 4, 5):
                return 75
            return 65
        for tag_id, multiplicador in MULTIPLICADORES_FIXOS.items():
            if tag_id in tag_ids:
                return multiplicador
        return 1