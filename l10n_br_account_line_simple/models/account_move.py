from odoo import fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    company_nfe_environment = fields.Selection(
        related="company_id.nfe_environment",
        string="Ambiente NFe da Empresa",
    )