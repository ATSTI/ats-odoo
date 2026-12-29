from odoo import api, models

from .benefit_utils import icms_benefit_onchange


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    # _inherits traz os campos da linha fiscal, não os métodos nem os onchanges.
    # Mesmo padrão usado pelo l10n_br_account para o _onchange_icms_fields.
    @api.onchange("icms_tax_benefit_id")
    def _onchange_icms_tax_benefit_id_set_ncm(self):
        if self.fiscal_document_line_id:
            self.fiscal_document_line_id._propagate_icms_benefit_to_ncm()

    @api.onchange("icms_tax_id", "icms_cst_id")
    def _onchange_icms_cst_benefit(self):
        # a lógica roda na própria linha da fatura, não na linha fiscal delegada
        return icms_benefit_onchange(self)