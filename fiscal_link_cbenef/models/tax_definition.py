# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import api, models
 
 
class TaxDefinition(models.Model):
    _inherit = "l10n_br_fiscal.tax.definition"
 
    # permite digitar o código ou parte da descrição na busca
    _rec_names_search = ["name", "code", "description"]
 
    @api.depends("tax_group_id", "tax_id", "cst_code", "is_benefit", "code", "description")
    def _compute_display_name(self):
        super()._compute_display_name()
        for rec in self.filtered(lambda r: r.is_benefit and r.code):
            rec.display_name = f"{rec.code} - {rec.description or ''}"

