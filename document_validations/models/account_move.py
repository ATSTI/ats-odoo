# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

import re
from odoo import models, _, api, fields
from odoo.exceptions import UserError
from erpbrasil.assinatura.excecoes import CertificadoExpirado

from odoo.addons.l10n_br_fiscal.constants.fiscal import (
    MODELO_FISCAL_NFE,
 )


class AccountMove(models.Model):
    _inherit = "account.move"
    _inherits = {"l10n_br_fiscal.document": "fiscal_document_id"}

    company_nfe_environment = fields.Selection(related='company_id.nfe_environment')
    
    def _get_xml_error_message(self):
        self.ensure_one()
        erros = ""

        try:
            certificado = self.company_id._get_br_ecertificate()
        except CertificadoExpirado:
            erros += " **** ATENÇÃO: Certificado digital expirado. Atualize o certificado. **** "
        max = ""
        if self.partner_id.street_name and self.partner_id.district:
            max = self.partner_id.street_name or "" + self.partner_id.street2 or "" + self.partner_id.district or ""
        
        if not self.partner_id.legal_name:
            erros += "\n Cadastro do parceiro sem Razão social."
        if not self.partner_id.vat:
            erros += "\n Cadastro do parceiro sem CNPJ/CPF."
        if not self.partner_id.zip:
            erros += "\n Cadastro do parceiro sem CEP."
        if self.partner_id.zip:
            cep = re.sub('[^0-9]', '', self.partner_id.zip)
            if not len(cep) == 8:
                erros += "\n CEP errado no cadastro."
        if not self.partner_id.street_name:
            erros += "\n Cadastro do parceiro sem Rua."
        if not self.partner_id.street_number:
            erros += "\n Cadastro do parceiro sem NÚMERO."
        if not self.partner_id.district:
            erros += "\n Cadastro do parceiro sem Bairro."
        if not self.partner_id.city_id:
            erros += "\n Cadastro do parceiro sem CIDADE."
        if self.partner_id.phone:
            fone = re.sub('[^0-9]', '', self.partner_id.phone)
            if len(fone) > 13:
                erros += "\n Número de telefone inválido."
        if len(max) > 60:
            erros += "\n Rua + Bairro + Complemento deve ser menor que 60 caracteres."
        if self.partner_id.name and len(self.partner_id.name) > 60:
            erros += "\n Nome deve ser menor que 60 caracteres."
        if self.partner_id.legal_name and len(self.partner_id.legal_name) > 60:
            erros += "\n Razão social deve ser menor que 60 caracteres."
        if self.fiscal_operation_id.name and len(self.fiscal_operation_id.name) > 60:
            erros += "\n Natureza da operação deve ser menor que 60 caracteres."

        return erros or False
  
    @api.onchange("partner_id")
    def _onchange_partner_id(self):
        result = super()._onchange_partner_id()

        if self.partner_id and self.document_type_id.code == MODELO_FISCAL_NFE:
            self.write({'xml_error_message': self._get_xml_error_message()})
        else:
            self.write({'xml_error_message': False})

        return result

    def action_post(self):
        if self.document_type_id and self.document_type_id.code in (
                MODELO_FISCAL_NFE
        ):
            item = 0
            msg = ""
            for line in self.invoice_line_ids:                
                if not line.icms_cst_id:
                    item += 1
                    msg += f"\n {item} - {line.name};"
            if msg:
                msg = f"{'Item' if item == 1 else 'Itens'} sem informação do CST do ICMS: \n {msg}"
                raise UserError(_(msg))
        return super().action_post()

    # quando o cliente emite somente nota, acontece de precisar trocar a operacao
    # isso corrige a operacao em todas as linhas da fatura
    @api.onchange("fiscal_operation_id")
    def _onchange_fiscal_operation_id(self):
        if self.fiscal_operation_id:
            for line in self.invoice_line_ids:
                line.fiscal_operation_id = self.fiscal_operation_id.id
                # corrige o parceiro da linha fiscal, caso seja diferente do parceiro da fatura
                # isso gera problema se ele for outro uf nao carrega o cfop correto
                if line.fiscal_document_line_id.partner_id != self.partner_id:
                    line.fiscal_document_line_id.partner_id = self.partner_id
                line._compute_all_tax()
