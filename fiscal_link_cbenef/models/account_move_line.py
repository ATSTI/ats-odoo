# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import api, models

class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    # _inherits traz os campos da linha fiscal, não os métodos nem os onchanges.
    # Mesmo padrão usado pelo l10n_br_account para o _onchange_icms_fields.
    @api.onchange("icms_tax_benefit_id")
    def _onchange_icms_tax_benefit_id_set_ncm(self):
        if self.fiscal_document_line_id:
            self.fiscal_document_line_id._propagate_icms_benefit_to_ncm()
