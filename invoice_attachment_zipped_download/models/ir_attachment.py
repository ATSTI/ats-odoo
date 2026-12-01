# Copyright 2026
# License AGPL-3.0 or later

import mimetypes
import os
import re
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

from odoo import models
from odoo.exceptions import UserError


class IrAttachment(models.Model):
    _inherit = "ir.attachment"

    def _compute_zip_file_name_from_content(self, content):
        """Compute a safe filename using the attachment and its content."""
        self.ensure_one()

        file_name = super()._compute_zip_file_name()

        raw_name = (
            file_name
            or self.name
            or "anexo_{}".format(self.id)
        )

        clean_name = re.sub(
            r'[\\/*?:"<>|]',
            "_",
            raw_name,
        ).strip()

        if not clean_name:
            clean_name = "anexo_{}".format(self.id)

        mimetype = self.mimetype or ""

        expected_ext = ""

        # Identify extension using mimetype.
        if mimetype == "application/pdf":
            expected_ext = ".pdf"
        elif mimetype:
            expected_ext = mimetypes.guess_extension(mimetype) or ""

        if expected_ext == ".jpe":
            expected_ext = ".jpg"

        # Identify PDF using its actual binary signature.
        if not expected_ext or mimetype != "application/pdf":
            if content and b"%PDF-" in content[:1024]:
                expected_ext = ".pdf"

        # Replace an incorrect extension instead of duplicating it.
        if expected_ext:
            name, current_ext = os.path.splitext(clean_name)

            if current_ext.lower() != expected_ext.lower():
                clean_name = "{}{}".format(
                    name if current_ext else clean_name,
                    expected_ext,
                )

        return clean_name

    def _compute_zip_file_name(self):
        """Compatibility with the original attachment ZIP module."""
        self.ensure_one()

        content = self.raw or b""

        return self._compute_zip_file_name_from_content(content)

    def _create_temp_zip(self):
        """Create ZIP with validated attachment contents."""
        zip_buffer = BytesIO()
        used_names = set()

        with ZipFile(
            zip_buffer,
            mode="w",
            compression=ZIP_DEFLATED,
        ) as zip_file:

            for attachment in self:
                attachment.check("read")

                try:
                    content = attachment.raw

                except Exception as exc:
                    raise UserError(
                        "Não foi possível ler o anexo '{}': {}".format(
                            attachment.name,
                            str(exc),
                        )
                    )

                if content is None:
                    content = b""

                if not isinstance(content, bytes):
                    content = bytes(content)

                # Check whether the binary was read completely.
                if len(content) != attachment.file_size:
                    raise UserError(
                        "O anexo '{}' foi lido incorretamente. "
                        "Tamanho esperado: {} bytes. "
                        "Tamanho recebido: {} bytes.".format(
                            attachment.name,
                            attachment.file_size,
                            len(content),
                        )
                    )

                file_name = attachment._compute_zip_file_name_from_content(
                    content
                )

                # Avoid duplicate filenames inside the ZIP.
                base_name, extension = os.path.splitext(file_name)
                unique_name = file_name
                counter = 2

                while unique_name.lower() in used_names:
                    unique_name = "{} ({}){}".format(
                        base_name,
                        counter,
                        extension,
                    )
                    counter += 1

                used_names.add(unique_name.lower())

                zip_file.writestr(
                    unique_name,
                    content,
                )

        # The ZIP central directory is finalized after closing ZipFile.
        zip_buffer.seek(0)

        return zip_buffer