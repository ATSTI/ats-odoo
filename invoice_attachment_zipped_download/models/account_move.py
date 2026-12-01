# Copyright 2024 Tecnativa - Víctor Martínez
# License AGPL-3.0 or later

from odoo import models


class AccountMove(models.Model):
    _name = "account.move"
    _inherit = ["account.move", "ir.attachment.action_download"]

    def _get_downloadable_attachments(self):
        """Get attachments linked to account moves."""
        return self.env["ir.attachment"].search(
            [
                ("res_model", "=", "account.move"),
                ("res_id", "in", self.ids),
            ]
        )