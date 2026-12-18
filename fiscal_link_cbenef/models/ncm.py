# License AGPL-3 - See http://www.gnu.org/licenses/agpl-3.0.html

from odoo import api, models, fields

class Ncm(models.Model):
    _inherit = "l10n_br_fiscal.ncm"

    icms_tax_benefit_id = fields.Many2one(
        "l10n_br_fiscal.tax.definition",
        string="Benefício Fiscal",
        domain="[('is_benefit', '=', True), ('tax_domain', '=', 'icms'), ('state_from_id.code', '=', 'SP')]"
    )
