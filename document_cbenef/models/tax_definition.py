from odoo import api, models


class TaxDefinition(models.Model):
    _inherit = "l10n_br_fiscal.tax.definition"

    # permite digitar o código ou parte da descrição na busca
    _rec_names_search = ["name", "code", "description"]

    def _get_complete_name(self):
        if self.is_benefit and self.code:
            return f"{self.code} - {self.description or ''}"
        return super()._get_complete_name()

    @api.depends("tax_group_id", "tax_id", "cst_code", "is_benefit", "code", "description")
    def _compute_display_name(self):
        return super()._compute_display_name()