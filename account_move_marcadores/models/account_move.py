from odoo import models, fields


class AccountMove(models.Model):
    _inherit = 'account.move'

    category_id = fields.Many2many(
        comodel_name='res.partner.category',
        relation='account_move_partner_category_rel',
        column1='account_move_id',
        column2='category_id',
        string='Marcadores',
    )