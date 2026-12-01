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

        raw_name = attachment.name or file_name or "anexo_{}".format(
            attachment.id
        )
        clean_name = re.sub(r'[\\/*?:"<>|]', "_", raw_name).strip()

        expected_ext = ""

        # 1. Identifica pela extensão já existente no nome.
        extension = mimetypes.guess_extension(
            attachment.mimetype or ""
        ) or ""

        if extension == ".jpe":
            extension = ".jpg"

        if attachment.mimetype == "application/pdf":
            expected_ext = ".pdf"
        elif extension:
            expected_ext = extension
        else:
            # 2. Identifica pelo conteúdo real do arquivo.
            try:
                content = attachment.raw
                if content and content.startswith(b"%PDF-"):
                    expected_ext = ".pdf"
            except (AttributeError, ValueError):
                pass

        # 3. Se já possui a extensão correta, mantém o nome.
        if expected_ext:
            if not clean_name.lower().endswith(expected_ext.lower()):
                clean_name = "{}{}".format(clean_name, expected_ext)

        return clean_name

