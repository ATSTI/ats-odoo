# Copyright 2024 Tecnativa - Víctor Martínez
# License AGPL-3.0 or later (https://gnu.org).

import mimetypes
import re
from odoo import models


class AccountMove(models.Model):
    _name = "account.move"
    _inherit = ["account.move", "ir.attachment.action_download"]

    def _get_downloadable_attachments(self):
        """Overwrite to get the attachments from template or variants."""
        return self.env["ir.attachment"].search(
            [
                ("res_model", "=", "account.move"),
                ("res_id", "in", self.ids),
            ]
        )

    def _compute_zip_file_name(self, attachment):
        file_name = super()._compute_zip_file_name(attachment)

        expected_ext = ""
        if attachment.mimetype:
            if attachment.mimetype == "application/pdf":
                expected_ext = ".pdf"
            else:
                expected_ext = mimetypes.guess_extension(attachment.mimetype) or ""
                if expected_ext == ".jpe":
                    expected_ext = ".jpg"

        if expected_ext and not file_name.lower().endswith(expected_ext.lower()):
            raw_name = attachment.name or file_name or f"anexo_{attachment.id}"
            clean_name = re.sub(r'[\\/*?:"<>|]', "_", raw_name).strip()
            if not clean_name.lower().endswith(expected_ext.lower()):
                clean_name = f"{clean_name}{expected_ext}"
            return clean_name

        return file_name
