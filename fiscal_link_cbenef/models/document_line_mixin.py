# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import api, models

class DocumentLineMixin(models.AbstractModel):
    _inherit = "l10n_br_fiscal.document.line.mixin"
 
    @api.onchange(
        "icms_base",
        "icms_percent",
        "icms_reduction",
        "icms_value",
        "icms_destination_base",
        "icms_origin_percent",
        "icms_destination_percent",
        "icms_sharing_percent",
        "icms_origin_value",
        "icms_tax_benefit_id",
    )
    def _onchange_icms_fields(self):
        benefit = self.icms_tax_benefit_id
        # benefício sem imposto: mantém o ICMS e o CST que já estão na linha
        if benefit and not benefit.tax_id:
            return
        return super()._onchange_icms_fields()
