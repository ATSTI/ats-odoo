# models/fsm_location.py
from odoo import api, models


class FsmLocation(models.Model):
    _inherit = "fsm.location"

    def _get_default_analytic_account(self):
        return self.env["account.analytic.account"].search(
            [("name", "ilike", "Interno")], limit=1
        )

    def _set_analytic_account(self):
        """Vincula a conta analítica 'Interno' aos locais que não têm."""
        account = self._get_default_analytic_account()
        if not account:
            return
        for rec in self.filtered(lambda r: not r.analytic_account_id):
            rec.analytic_account_id = account.id

    # @api.model_create_multi
    # def create(self, vals_list):
    #     records = super().create(vals_list)
    #     records._set_analytic_account()
    #     return records