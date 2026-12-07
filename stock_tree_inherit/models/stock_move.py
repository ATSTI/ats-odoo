from odoo import api, fields, models


class StockMove(models.Model):
    _inherit = 'stock.move'

    lot_names_display = fields.Char(
        string='Lote/Número de Série',
        compute='_compute_lot_names_display',
    )

    @api.depends('move_line_ids.lot_id', 'move_line_ids.lot_name')
    def _compute_lot_names_display(self):
        for move in self:
            names = []
            for line in move.move_line_ids:
                name = line.lot_id.name or line.lot_name
                if name and name not in names:
                    names.append(name)
            move.lot_names_display = ', '.join(names)