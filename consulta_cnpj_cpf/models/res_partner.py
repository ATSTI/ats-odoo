# Copyright (C) 2020  KMEE - www.kmee.com.br
# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

import logging
from datetime import datetime

from erpbrasil.assinatura import certificado as cert
from erpbrasil.edoc.nfe import NFe as edoc_nfe
from erpbrasil.transmissao import TransmissaoSOAP
from requests import Session

from odoo import _, fields, models
from odoo.exceptions import UserError


_logger = logging.getLogger(__name__)

try:
    from erpbrasil.base.misc import punctuation_rm
    from erpbrasil.base.fiscal import cnpj_cpf
except ImportError:
    _logger.error("Biblioteca erpbrasil.base não instalada")


class ResPartner(models.Model):
    _inherit = "res.partner"
    

    def _processador(self, uf):
        if not self.env.user.company_id.certificate_id:
            raise UserError(_("Certificado não encontrado"))

        certificado = self.env.user.company_id._get_br_ecertificate()
        session = Session()
        session.verify = False
        transmissao = TransmissaoSOAP(certificado, session)
        return edoc_nfe(
            transmissao,
            uf.ibge_code,
            versao="4.00",
            ambiente=self.env.user.company_id.nfe_environment,
        )

    def action_consultar_cad(self):
        if self.state_id:
            uf = self.state_id
        else:
            uf = self.env.user.company_id.state_id
        processador = self._processador(uf)
        cpf = None
        cnpj = None
        ie = None
        if self.company_type == 'person':
            if self.vat:
                cpf = punctuation_rm(self.vat)
            else:
                return
        else:
            if self.l10n_br_ie_code:
                ie = punctuation_rm(self.l10n_br_ie_code)
            elif self.vat:
                cnpj = punctuation_rm(self.vat)
            else:
                return
        evento = processador.consultar_cadastro(
            uf.code,
            cnpj,
            cpf,
            ie,
        )

        response_xml = evento.retorno.content.decode("utf-8")
        response = evento.resposta.infCons
        if response.cStat == "111":
            # encontrou um cadastro
            for info in response.infCad:
                cep = info.ender.CEP
                cep = f"{cep[:5]}-{cep[5:8]}"
                city = self._find_city(ender=info.ender)
                vals = {
                    "name": info.xNome,
                    "legal_name": info.xNome,
                    "l10n_br_ie_code": info.IE,
                    "city_id": city[0].id,
                    "state_id": city.state_id.id,
                    "country_id": city.country_id.id,
                    "street_name": info.ender.xLgr,
                    "street_number": info.ender.nro,
                    "district": info.ender.xBairro,
                    "street2": info.ender.xCpl,
                    "zip": cep,
                }
                if not self.vat:
                    vals["vat"] = cnpj_cpf.formata(str(info.CNPJ))
                if not self.l10n_br_ie_code:
                    vals["l10n_br_ie_code"] = info.IE
                if info.xRegApur == "SIMPLES NACIONAL":
                    vals["ind_ie_dest"] = "1"
                    vals["tax_framework"] = "1"
                elif info.xRegApur == "NORMAL - REGIME PERIÓDICO DE APURAÇÃO":
                    vals["ind_ie_dest"] = "1"
                    vals["tax_framework"] = "3"
                self.update(vals)
        elif response.cStat != "100":
            raise UserError(_(f"Erro na busca : {response.cStat}-{response.xMotivo}/{uf.code}"))

    def _find_city(self, ender):
        if not ender:
            return False
        if ender.cMun:
            city = self.env['res.city'].search([
                ('ibge_code', '=', ender.cMun)
            ])
            return city
        elif ender.xMun:
            city = self.env['res.city'].search([
                ('name_normalized', 'ilike', ender.xMun)
            ])
            return city