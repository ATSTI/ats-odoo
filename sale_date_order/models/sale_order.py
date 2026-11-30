# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import _, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    date_order = fields.Datetime(
        string="Order Date",
        required=True,
        readonly=False,
        copy=False,
        states={},
        help="Creation date of draft/sent orders,\nConfirmation date of confirmed orders.",
        default=fields.Datetime.now
    )

    def _prepare_confirmation_values(self):
        if self.date_order:
            return {
                'state': 'sale'
            }
        else:
            return {
                'state': 'sale',
                'date_order': fields.Datetime.now()
            }
