import re
import unicodedata

from odoo import models, fields, api


class ResCity(models.Model):
    _inherit = 'res.city'

    name_normalized = fields.Char(
        string='Nome normalizado',
        compute='_compute_name_normalized',
        store=True,
    )

    @api.depends('name')
    def _compute_name_normalized(self):
        for record in self:
            if record.name:
                normalized = unicodedata.normalize('NFKD', record.name)
                normalized = normalized.encode('ASCII', 'ignore').decode('ASCII')
                normalized = re.sub(r'[^a-zA-Z0-9 ]', '', normalized)
                record.name_normalized = normalized.upper()
            else:
                record.name_normalized = False