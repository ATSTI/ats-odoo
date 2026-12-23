import re

from nfelib.nfe.bindings.v4_0.nfe_v4_00 import Nfe

from odoo import models

TEXTO_PRODUTO = (
    "NOTA FISCAL EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL"
)
TEXTO_DESTINATARIO = (
    "NF-E EMITIDA EM AMBIENTE DE HOMOLOGACAO - SEM VALOR FISCAL"
)


class Document(models.Model):
    _inherit = "l10n_br_fiscal.document"

    def _serialize(self, edocs):
        for record in self:
            inicio = len(edocs)
            edocs = super(Document, record)._serialize(edocs)
            for edoc in edocs[inicio:]:
                record._ajustar_nfce(edoc)
        return edocs

    def _ajustar_nfce(self, edoc):
        inf_nfe = getattr(edoc, "infNFe", None)
        if not inf_nfe:
            return

        mod = inf_nfe.ide.mod
        nfce = str(getattr(mod, "value", mod)) == "65"
        tp_amb = inf_nfe.ide.tpAmb
        homologacao = str(getattr(tp_amb, "value", tp_amb)) == "2"

        order = self.env["pos.order"].sudo().search(
            [("account_move.fiscal_document_id", "=", self.id)], limit=1
        )

        # Consumidor anônimo: o destinatário vem somente do pedido
        if nfce and order.partner_id.is_anonymous_consumer:
            doc = re.sub(r"\D", "", order.cnpj_cpf or "")
            dest = None
            if len(doc) == 11:
                dest = Nfe.InfNfe.Dest(CPF=doc, indIEDest="9")
            elif len(doc) == 14:
                dest = Nfe.InfNfe.Dest(CNPJ=doc, indIEDest="9")
            inf_nfe.dest = dest

        if homologacao:
            if nfce and inf_nfe.det:
                inf_nfe.det[0].prod.xProd = TEXTO_PRODUTO
            if inf_nfe.dest:
                inf_nfe.dest.xNome = TEXTO_DESTINATARIO